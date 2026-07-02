from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import DiscoveryResult
from .serializers import DiscoveryResultSerializer
from .tasks import run_discovery
from apps.targets.models import Target
from apps.authentication.permissions import IsAuditor, IsViewer
from apps.action_log.models import ActionLog

class DiscoveryResultViewSet(viewsets.ModelViewSet):
    queryset = DiscoveryResult.objects.all().order_by('-started_at')
    serializer_class = DiscoveryResultSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, IsViewer]
        else:
            permission_classes = [permissions.IsAuthenticated, IsAuditor]
        return [p() for p in permission_classes]
    
    def get_queryset(self):
        queryset = DiscoveryResult.objects.all().order_by('-started_at')
        target_id = self.request.query_params.get('target')
        if target_id:
            queryset = queryset.filter(target_id=target_id)
        return queryset
    
    def create(self, request, *args, **kwargs):
        target_id = request.data.get('target')
        if not target_id:
            return Response({'error': 'target est requis'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            target = Target.objects.get(id=target_id)
        except Target.DoesNotExist:
            return Response({'error': 'Cible introuvable'}, status=status.HTTP_404_NOT_FOUND)
        
        # Vérifier qu'il n'y a pas déjà un scan en cours
        running = DiscoveryResult.objects.filter(target=target, status='running').exists()
        if running:
            return Response(
                {'error': 'Un scan est déjà en cours pour cette cible'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Lancer la tâche Celery
        task = run_discovery.delay(target_id, request.user.id)
        
        ActionLog.objects.create(
            user=request.user,
            action_type='run_discovery',
            description=f"Lancement de la découverte sur {target.name}",
            target=target,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return Response({
            'task_id': task.id,
            'message': 'Scan de découverte lancé',
            'target_name': target.name
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=False, methods=['get'])
    def by_target(self, request):
        target_id = request.query_params.get('target_id')
        if not target_id:
            return Response({'error': 'target_id requis'}, status=status.HTTP_400_BAD_REQUEST)
        
        results = self.get_queryset().filter(target_id=target_id)
        serializer = self.get_serializer(results, many=True)
        return Response(serializer.data)
