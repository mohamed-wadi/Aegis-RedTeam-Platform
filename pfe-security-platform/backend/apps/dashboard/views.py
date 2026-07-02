from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from apps.targets.models import Target
from apps.audit.models import Audit, Vulnerability
from apps.exploitation.models import ExploitationSession
from apps.action_log.models import ActionLog
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # 1. Comptes globaux
        targets_count = Target.objects.count()
        audits_count = Audit.objects.count()
        active_sessions_count = ExploitationSession.objects.filter(status='active').count()
        
        # 2. Répartition des vulnérabilités par sévérité
        severity_stats = Vulnerability.objects.values('severity').annotate(count=Count('id'))
        severities = {
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0,
            'info': 0
        }
        for item in severity_stats:
            sev = item['severity']
            if sev in severities:
                severities[sev] = item['count']
                
        # 3. Activité récente (10 derniers logs d'action)
        recent_logs = ActionLog.objects.all().order_by('-created_at')[:10]
        logs_data = []
        for log in recent_logs:
            logs_data.append({
                'id': log.id,
                'user': log.user.username if log.user else 'System',
                'action_type': log.action_type,
                'description': log.description,
                'created_at': log.created_at,
                'ip_address': log.ip_address
            })
            
        # 4. Évolution sur les 7 derniers jours (simulation ou agrégation réelle)
        # Comptons le nombre d'audits terminés par jour
        history_data = []
        now = timezone.now()
        for i in range(6, -1, -1):
            day = now - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            audits_day = Audit.objects.filter(
                completed_at__range=(day_start, day_end),
                status='completed'
            ).count()
            
            vulns_day = Vulnerability.objects.filter(
                created_at__range=(day_start, day_end)
            ).count()
            
            history_data.append({
                'date': day.strftime('%d/%m'),
                'audits': audits_day,
                'vulnerabilities': vulns_day
            })
            
        return Response({
            'counters': {
                'targets': targets_count,
                'audits': audits_count,
                'active_sessions': active_sessions_count,
                'total_vulnerabilities': sum(severities.values())
            },
            'severities': severities,
            'recent_activity': logs_data,
            'history': history_data
        })
