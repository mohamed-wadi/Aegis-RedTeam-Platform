import time
from celery import shared_task
from django.utils import timezone
from django.contrib.auth.models import User
from apps.targets.models import Target
from apps.discovery.models import DiscoveryResult, Port, Technology
from apps.discovery.scanners.port_scanner import PortScanner
from apps.discovery.scanners.tech_detector import TechDetector
from apps.action_log.models import ActionLog

@shared_task(bind=True, max_retries=2, default_retry_delay=30)
def run_discovery(self, target_id, user_id):
    """Tâche Celery qui orchestre la découverte complète d'une cible"""
    
    start_time = time.time()
    
    try:
        target = Target.objects.get(id=target_id)
        user = User.objects.get(id=user_id)
        
        discovery = DiscoveryResult.objects.create(
            target=target,
            status='running',
            created_by=user
        )
        
        # Étape 1 : Scan de ports
        scanner = PortScanner(
            target_ip=target.ip_address or '127.0.0.1',
            ports="1-10000",
            speed="T4"
        )
        
        port_result = scanner.run()
        
        if port_result['success']:
            ports_to_create = []
            for port_data in port_result['ports']:
                ports_to_create.append(Port(
                    discovery=discovery,
                    port_number=port_data['port_number'],
                    protocol=port_data['protocol'],
                    state=port_data['state'],
                    service_name=port_data.get('service_name', ''),
                    service_version=port_data.get('service_version', ''),
                    service_product=port_data.get('service_product', ''),
                    banner=port_data.get('banner', '')
                ))
            
            if ports_to_create:
                Port.objects.bulk_create(ports_to_create)
        
        # Étape 2 : Détection des technologies (seulement webapp ou api)
        if target.target_type in ['webapp', 'api']:
            detector = TechDetector(target_url=target.url)
            tech_result = detector.run()
            
            if tech_result['success']:
                techs_to_create = []
                for tech_data in tech_result['technologies']:
                    techs_to_create.append(Technology(
                        discovery=discovery,
                        name=tech_data['name'],
                        version=tech_data.get('version', ''),
                        category=tech_data.get('category', 'other'),
                        confidence=tech_data.get('confidence', 100)
                    ))
                
                if techs_to_create:
                    Technology.objects.bulk_create(techs_to_create)
        
        # Finaliser
        duration = int(time.time() - start_time)
        discovery.status = 'completed'
        discovery.completed_at = timezone.now()
        discovery.duration_seconds = duration
        discovery.raw_output = port_result.get('raw_output', '')
        discovery.save()
        
        # Journalisation
        ActionLog.objects.create(
            user=user,
            action_type='run_discovery',
            description=f"Découverte terminée sur {target.name} - {len(port_result.get('ports', []))} ports trouvés",
            target=target
        )
        
        return {
            'discovery_id': discovery.id,
            'ports_count': len(port_result.get('ports', [])),
            'duration': duration,
            'status': 'completed'
        }
        
    except Target.DoesNotExist:
        return {'error': f'Target {target_id} introuvable', 'status': 'failed'}
    except User.DoesNotExist:
        return {'error': f'User {user_id} introuvable', 'status': 'failed'}
    except Exception as e:
        if 'discovery' in locals():
            discovery.status = 'failed'
            discovery.error_message = str(e)
            discovery.completed_at = timezone.now()
            discovery.duration_seconds = int(time.time() - start_time)
            discovery.save()
        return {'error': str(e), 'status': 'failed'}
