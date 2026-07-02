from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from apps.action_log.models import ActionLog

@shared_task(bind=True)
def cleanup_old_logs(self):
    """Supprime les journaux d'actions vieux de plus de 90 jours"""
    limit_date = timezone.now() - timedelta(days=90)
    deleted_count, _ = ActionLog.objects.filter(created_at__lt=limit_date).delete()
    print(f"=== Cleaned up {deleted_count} action logs older than 90 days ===")
    return {'deleted_count': deleted_count}
