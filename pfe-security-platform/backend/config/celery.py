import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('pfe_platform')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'sync-wazuh-alerts-every-60s': {
        'task': 'apps.wazuh_integration.tasks.sync_wazuh_alerts',
        'schedule': 60.0,
        'args': (),
    },
    'cleanup-old-logs-daily': {
        'task': 'apps.action_log.tasks.cleanup_old_logs',
        'schedule': crontab(hour=3, minute=0),
        'args': (),
    },
}

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
