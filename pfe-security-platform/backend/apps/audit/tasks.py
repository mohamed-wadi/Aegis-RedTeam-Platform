import time
from celery import shared_task
from django.utils import timezone
from django.contrib.auth.models import User
from apps.targets.models import Target
from apps.audit.models import Audit, Vulnerability
from apps.audit.checks.http_headers import HTTPHeadersCheck
from apps.audit.checks.cookies_check import CookiesCheck
from apps.audit.checks.tls_check import TLSCheck
from apps.audit.checks.info_disclosure import InfoDisclosureCheck
from apps.audit.checks.admin_pages import AdminPagesCheck
from apps.audit.checks.directory_scan import DirectoryScanCheck
from apps.audit.checks.misconfiguration import MisconfigurationCheck
from apps.action_log.models import ActionLog

CHECK_LIST = [
    HTTPHeadersCheck,
    CookiesCheck,
    TLSCheck,
    InfoDisclosureCheck,
    AdminPagesCheck,
    DirectoryScanCheck,
    MisconfigurationCheck,
]

@shared_task(bind=True, max_retries=2, default_retry_delay=30)
def run_audit(self, target_id, user_id):
    start_time = time.time()
    
    try:
        target = Target.objects.get(id=target_id)
        user = User.objects.get(id=user_id)
        
        audit = Audit.objects.create(
            target=target,
            status='running',
            created_by=user
        )
        
        all_vulnerabilities = []
        
        for CheckClass in CHECK_LIST:
            try:
                checker = CheckClass(target_url=target.url, target_ip=target.ip_address or '127.0.0.1')
                vulns = checker.run()
                
                for vuln_data in vulns:
                    vuln = Vulnerability(
                        audit=audit,
                        name=vuln_data.get('name', 'Vulnérabilité inconnue'),
                        description=vuln_data.get('description', ''),
                        severity=vuln_data.get('severity', 'medium'),
                        status=vuln_data.get('status', 'potential'),
                        cvss_score=vuln_data.get('cvss_score'),
                        affected_url=vuln_data.get('affected_url', target.url),
                        affected_parameter=vuln_data.get('affected_parameter', ''),
                        evidence=vuln_data.get('evidence', ''),
                        remediation=vuln_data.get('remediation', ''),
                        reference_urls=vuln_data.get('reference_urls', []),
                        check_name=CheckClass.__name__.replace('Check', '').lower()
                    )
                    all_vulnerabilities.append(vuln)
            
            except Exception as e:
                print(f"Erreur dans le check {CheckClass.__name__}: {e}")
        
        if all_vulnerabilities:
            Vulnerability.objects.bulk_create(all_vulnerabilities)
        
        # Calculer le score et le risque
        audit.security_score = audit.calculate_score()
        audit.risk_level = audit.calculate_risk_level()
        
        # Compter par sévérité
        severity_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'info': 0}
        for v in all_vulnerabilities:
            severity_counts[v.severity] = severity_counts.get(v.severity, 0) + 1
        
        audit.summary = (
            f"Audit terminé: {len(all_vulnerabilities)} vulnérabilités trouvées. "
            f"Critiques: {severity_counts['critical']}, "
            f"Élevées: {severity_counts['high']}, "
            f"Moyennes: {severity_counts['medium']}, "
            f"Faibles: {severity_counts['low']}"
        )
        
        duration = int(time.time() - start_time)
        audit.duration_seconds = duration
        audit.completed_at = timezone.now()
        audit.status = 'completed'
        audit.save()
        
        ActionLog.objects.create(
            user=user,
            action_type='run_audit',
            description=f"Audit terminé sur {target.name} - {len(all_vulnerabilities)} vulnérabilités",
            target=target
        )
        
        return {
            'audit_id': audit.id,
            'vulnerabilities_count': len(all_vulnerabilities),
            'security_score': audit.security_score,
            'risk_level': audit.risk_level,
            'duration': duration,
            'status': 'completed'
        }
        
    except Target.DoesNotExist:
        return {'error': f'Target {target_id} introuvable', 'status': 'failed'}
    except Exception as e:
        if 'audit' in locals():
            audit.status = 'failed'
            audit.error_message = str(e)
            audit.completed_at = timezone.now()
            audit.duration_seconds = int(time.time() - start_time)
            audit.save()
        return {'error': str(e), 'status': 'failed'}
