from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Audit, Vulnerability, ExploitSuggestion
from .serializers import AuditSerializer, VulnerabilitySerializer, ExploitSuggestionSerializer
from .tasks import run_audit
from apps.targets.models import Target
from apps.authentication.permissions import IsAuditor, IsViewer
from apps.action_log.models import ActionLog

class AuditViewSet(viewsets.ModelViewSet):
    queryset = Audit.objects.all().order_by('-started_at')
    serializer_class = AuditSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, IsViewer]
        else:
            permission_classes = [permissions.IsAuthenticated, IsAuditor]
        return [p() for p in permission_classes]
    
    def get_queryset(self):
        queryset = Audit.objects.all().order_by('-started_at')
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
        
        running = Audit.objects.filter(target=target, status='running').exists()
        if running:
            return Response(
                {'error': 'Un audit est déjà en cours pour cette cible'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        task = run_audit.delay(target_id, request.user.id)
        
        ActionLog.objects.create(
            user=request.user,
            action_type='run_audit',
            description=f"Lancement de l'audit sur {target.name}",
            target=target,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return Response({
            'task_id': task.id,
            'message': 'Audit lancé',
            'target_name': target.name
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=True, methods=['get'])
    def vulnerabilities(self, request, pk=None):
        audit = self.get_object()
        vulns = audit.vulnerabilities.all()
        serializer = VulnerabilitySerializer(vulns, many=True)
        return Response(serializer.data)


class VulnerabilityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Vulnerability.objects.all().order_by('-severity', 'name')
    serializer_class = VulnerabilitySerializer
    filterset_fields = ['audit', 'severity', 'status', 'check_name']


class ExploitSuggestionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExploitSuggestion.objects.all()
    serializer_class = ExploitSuggestionSerializer
    filterset_fields = ['vulnerability_type', 'difficulty', 'risk']
    
    @action(detail=True, methods=['post'])
    def format(self, request, pk=None):
        suggestion = self.get_object()
        data = request.data
        formatted = suggestion.format_command(
            target_url=data.get('target_url', ''),
            target_ip=data.get('target_ip', ''),
            affected_url=data.get('affected_url', ''),
            parameter=data.get('parameter', ''),
            attacker_ip=data.get('attacker_ip', '192.168.122.10')
        )
        return Response({'formatted_command': formatted})
