from rest_framework import viewsets, permissions
from .models import ActionLog
from .serializers import ActionLogSerializer
from apps.authentication.permissions import IsAuditor

class ActionLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ActionLog.objects.all().order_by('-created_at')
    serializer_class = ActionLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuditor]
    filterset_fields = ['action_type', 'user', 'target']
    search_fields = ['description', 'ip_address']
