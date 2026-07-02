from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import WazuhConfig, WazuhAlert
from .serializers import WazuhConfigSerializer, WazuhAlertSerializer
from .tasks import sync_wazuh_alerts

class WazuhConfigViewSet(viewsets.ModelViewSet):
    queryset = WazuhConfig.objects.all()
    serializer_class = WazuhConfigSerializer
    permission_classes = [permissions.IsAuthenticated]


class WazuhAlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WazuhAlert.objects.all().order_by('-timestamp')
    serializer_class = WazuhAlertSerializer
    filterset_fields = ['rule_id', 'level', 'agent_id', 'agent_name']
    search_fields = ['description', 'full_log']
    
    @action(detail=False, methods=['post'], url_path='sync')
    def force_sync(self, request):
        """Déclenche immédiatement la synchronisation avec le Wazuh Manager"""
        result = sync_wazuh_alerts()
        return Response({
            'status': 'success',
            'synced_count': result.get('synced_count', 0)
        })
