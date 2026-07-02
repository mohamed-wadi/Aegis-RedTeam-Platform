from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MitreMapping, AttackChain
from .serializers import MitreMappingSerializer, AttackChainSerializer
from .advisor import RedTeamAdvisor, AttackContext
from apps.targets.models import Target
from apps.discovery.models import DiscoveryResult
from apps.audit.models import Audit
from apps.exploitation.models import ExploitationSession
from apps.action_log.models import ActionLog

class MitreMappingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MitreMapping.objects.all()
    serializer_class = MitreMappingSerializer
    filterset_fields = ['phase', 'vulnerability_type', 'technique_id']
    search_fields = ['technique_name', 'description']


class AttackChainViewSet(viewsets.ModelViewSet):
    queryset = AttackChain.objects.all().order_by('-created_at')
    serializer_class = AttackChainSerializer
    
    @action(detail=False, methods=['post'], url_path='advisor')
    def get_advice(self, request):
        """
        Génère des recommandations d'attaque basées sur l'état actuel de la cible.
        """
        target_id = request.data.get('target_id')
        if not target_id:
            return Response({'error': 'target_id est requis'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            target = Target.objects.get(id=target_id)
        except Target.DoesNotExist:
            return Response({'error': 'Cible introuvable'}, status=status.HTTP_404_NOT_FOUND)
            
        current_access_level = request.data.get('current_access_level', 'none')
        user_experience = request.data.get('user_experience', 'intermediate')
        
        # Récupérer le dernier scan de découverte
        last_disc = target.get_last_discovery()
        open_ports = []
        technologies = []
        if last_disc:
            open_ports = list(last_disc.ports.filter(state='open').values_list('port_number', flat=True))
            technologies = list(last_disc.technologies.values_list('name', flat=True))
            
        # Récupérer les vulnérabilités du dernier audit
        last_audit = target.get_last_audit()
        vulns_found = []
        if last_audit:
            for v in last_audit.vulnerabilities.all():
                vulns_found.append({
                    'name': v.name,
                    'severity': v.severity,
                    'check_name': v.check_name
                })
                
        # Récupérer les commandes exécutées et sessions d'exploitation
        last_session = target.exploitation_sessions.order_by('-started_at').first()
        last_cmds = []
        exploited_vulns = []
        if last_session:
            last_cmds = list(last_session.commands.values_list('command', flat=True)[:10])
            # Déduire des commandes si certaines vulnérabilités ont été exploitées
            for cmd in last_cmds:
                if 'sqlmap' in cmd:
                    exploited_vulns.append('sql_injection')
                if 'reverse' in cmd or 'nc ' in cmd:
                    exploited_vulns.append('command_injection')
        
        # Construire le contexte
        context = AttackContext(
            target_name=target.name,
            target_url=target.url,
            target_ip=target.ip_address or '127.0.0.1',
            open_ports=open_ports,
            technologies=technologies,
            vulnerabilities_found=vulns_found,
            exploited_vulnerabilities=exploited_vulns,
            extracted_data=[],
            current_access_level=current_access_level,
            last_commands=last_cmds,
            session_duration=3600,
            user_experience=user_experience
        )
        
        advisor = RedTeamAdvisor()
        recommendations = advisor.analyze(context)
        
        return Response({
            'target_id': target.id,
            'current_access_level': current_access_level,
            'recommendations': recommendations
        })
