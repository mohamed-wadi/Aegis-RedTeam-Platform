from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from .models import Report
from .serializers import ReportSerializer
from .tasks import generate_report
from apps.targets.models import Target
from apps.authentication.permissions import IsAuditor, IsViewer
from apps.action_log.models import ActionLog

class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.all().order_by('-created_at')
    serializer_class = ReportSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, IsViewer]
        else:
            permission_classes = [permissions.IsAuthenticated, IsAuditor]
        return [p() for p in permission_classes]
        
    def get_queryset(self):
        queryset = Report.objects.all().order_by('-created_at')
        target_id = self.request.query_params.get('target')
        if target_id:
            queryset = queryset.filter(target_id=target_id)
        return queryset
        
    def create(self, request, *args, **kwargs):
        target_id = request.data.get('target')
        report_type = request.data.get('report_type', 'pdf')
        
        if not target_id:
            return Response({'error': 'target est requis'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            target = Target.objects.get(id=target_id)
        except Target.DoesNotExist:
            return Response({'error': 'Cible introuvable'}, status=status.HTTP_404_NOT_FOUND)
            
        # Créer l'objet Report en statut pending
        report = Report.objects.create(
            target=target,
            report_type=report_type,
            status='pending',
            created_by=request.user
        )
        
        # Déclencher la tâche Celery asynchrone
        task = generate_report.delay(report.id)
        
        ActionLog.objects.create(
            user=request.user,
            action_type='request_report',
            description=f"Demande de génération de rapport {report_type.upper()} sur {target.name}",
            target=target,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        serializer = self.get_serializer(report)
        return Response({
            'report': serializer.data,
            'task_id': task.id,
            'message': 'Génération du rapport en cours'
        }, status=status.HTTP_202_ACCEPTED)
