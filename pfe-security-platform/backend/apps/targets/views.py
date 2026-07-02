from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Target
from .serializers import TargetSerializer
from .filters import TargetFilter
from apps.authentication.permissions import IsAuditor, IsViewer
from apps.action_log.models import ActionLog

class TargetViewSet(viewsets.ModelViewSet):
    """CRUD complet pour les cibles"""
    
    queryset = Target.objects.all().order_by('-created_at')
    serializer_class = TargetSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TargetFilter
    search_fields = ['name', 'url', 'ip_address', 'description', 'tags']
    ordering_fields = ['name', 'created_at', 'updated_at', 'port']
    ordering = ['-created_at']
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, IsViewer]
        else:
            permission_classes = [permissions.IsAuthenticated, IsAuditor]
        return [p() for p in permission_classes]
    
    def perform_create(self, serializer):
        target = serializer.save(created_by=self.request.user)
        ActionLog.objects.create(
            user=self.request.user,
            action_type='create_target',
            description=f"Création de la cible {target.name} ({target.url})",
            target=target,
            ip_address=self.request.META.get('REMOTE_ADDR')
        )
    
    def perform_update(self, serializer):
        target = serializer.save()
        ActionLog.objects.create(
            user=self.request.user,
            action_type='update_target',
            description=f"Modification de la cible {target.name}",
            target=target,
            ip_address=self.request.META.get('REMOTE_ADDR')
        )
    
    def perform_destroy(self, instance):
        ActionLog.objects.create(
            user=self.request.user,
            action_type='delete_target',
            description=f"Suppression de la cible {instance.name}",
            target=instance,
            ip_address=self.request.META.get('REMOTE_ADDR')
        )
        instance.delete()
