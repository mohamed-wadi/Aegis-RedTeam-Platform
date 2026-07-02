import os
import logging
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User
from apps.targets.models import Target
from apps.reporting.models import Report
from apps.reporting.generators.pdf_generator import PDFReportGenerator
from apps.reporting.generators.csv_generator import CSVReportGenerator
from apps.reporting.generators.json_generator import JSONReportGenerator
from apps.action_log.models import ActionLog

logger = logging.getLogger('pfe_platform')

@shared_task(bind=True, max_retries=1)
def generate_report(self, report_id):
    """Tâche Celery de génération de rapport de sécurité"""
    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        logger.error(f"Report {report_id} not found in database.")
        return {'status': 'failed', 'error': 'Rapport inexistant'}
        
    report.status = 'running'
    report.save()
    
    target = report.target
    report_type = report.report_type
    
    # Créer le répertoire de stockage dans media/reports/
    reports_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"rapport_audit_{target.name.lower().replace(' ', '_')}_{report_id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.{report_type}"
    file_path = os.path.join(reports_dir, filename)
    relative_file_path = os.path.join(settings.MEDIA_URL, 'reports', filename).replace('\\', '/')
    
    try:
        # Sélectionner le bon générateur
        if report_type == 'pdf':
            generator = PDFReportGenerator(target, file_path)
        elif report_type == 'csv':
            generator = CSVReportGenerator(target, file_path)
        elif report_type == 'json':
            generator = JSONReportGenerator(target, file_path)
        else:
            raise ValueError(f"Format de rapport non supporté: {report_type}")
            
        # Générer le fichier
        generator.generate()
        
        # Enregistrer et finaliser
        report.status = 'completed'
        report.file_path = relative_file_path
        report.save()
        
        # ActionLog
        ActionLog.objects.create(
            user=report.created_by,
            action_type='generate_report',
            description=f"Rapport {report_type.upper()} généré pour {target.name}",
            target=target
        )
        
        return {
            'status': 'completed',
            'report_id': report.id,
            'file_path': relative_file_path
        }
        
    except Exception as e:
        logger.error(f"Failed to generate report {report_id}: {e}")
        report.status = 'failed'
        report.save()
        return {'status': 'failed', 'error': str(e)}
