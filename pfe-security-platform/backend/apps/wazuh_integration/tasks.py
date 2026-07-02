import logging
from celery import shared_task
from django.utils import timezone
from dateutil.parser import parse as parse_date
from apps.wazuh_integration.models import WazuhConfig, WazuhAlert
from apps.wazuh_integration.client import WazuhAPIClient

logger = logging.getLogger('pfe_platform')

@shared_task(bind=True, max_retries=1)
def sync_wazuh_alerts(self):
    """Récupère les alertes du Wazuh Manager et les synchronise en base locale"""
    config = WazuhConfig.objects.filter(is_active=True).first()
    
    # S'il n'y a pas de config active, on crée une config fictive par défaut pour générer des simulations en dev
    if not config:
        config = WazuhConfig.objects.create(
            api_url="https://192.168.122.30:55000",
            username="wazuh-wui",
            password="admin",
            verify_ssl=False,
            is_active=True
        )
        
    client = WazuhAPIClient(
        url=config.api_url,
        user=config.username,
        password=config.password,
        verify_ssl=config.verify_ssl
    )
    
    logger.info(f"Syncing Wazuh alerts from: {config.api_url}")
    alerts = client.get_alerts(limit=50, level_min=3)
    
    synced_count = 0
    for alert_data in alerts:
        alert_id = alert_data.get('id')
        if not alert_id:
            continue
            
        # Éviter les doublons
        if WazuhAlert.objects.filter(alert_id=alert_id).exists():
            continue
            
        try:
            # parser le timestamp
            ts_str = alert_data.get('timestamp')
            timestamp = parse_date(ts_str) if ts_str else timezone.now()
            
            WazuhAlert.objects.create(
                alert_id=alert_id,
                rule_id=alert_data.get('rule', {}).get('id', 0),
                level=alert_data.get('rule', {}).get('level', 0),
                description=alert_data.get('rule', {}).get('description', ''),
                agent_id=alert_data.get('agent', {}).get('id', 'unknown'),
                agent_name=alert_data.get('agent', {}).get('name', 'unknown'),
                full_log=alert_data.get('full_log', ''),
                timestamp=timestamp
            )
            synced_count += 1
        except Exception as e:
            logger.error(f"Failed to save WazuhAlert {alert_id}: {e}")
            
    logger.info(f"Wazuh alerts sync completed. {synced_count} new alerts synced.")
    return {'synced_count': synced_count}
