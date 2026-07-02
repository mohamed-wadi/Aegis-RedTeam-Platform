from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import ProxyConfig, TorConfig
from .serializers import ProxyConfigSerializer, TorConfigSerializer
from .proxy_manager import TorManager, ProxyManager

class ProxyConfigViewSet(viewsets.ModelViewSet):
    queryset = ProxyConfig.objects.all()
    serializer_class = ProxyConfigSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        proxy = self.get_object()
        import requests
        try:
            proxies = {proxy.protocol: f"{proxy.protocol}://{proxy.host}:{proxy.port}"}
            r = requests.get('http://httpbin.org/ip', proxies=proxies, timeout=10)
            proxy.latency_ms = r.elapsed.microseconds // 1000
            proxy.last_tested = timezone.now()
            proxy.save()
            return Response({
                'status': 'ok',
                'ip': r.json().get('origin', 'inconnu'),
                'latency_ms': proxy.latency_ms
            })
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class TorConfigViewSet(viewsets.ModelViewSet):
    queryset = TorConfig.objects.all()
    serializer_class = TorConfigSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object_or_create_default(self):
        config = TorConfig.objects.first()
        if not config:
            config = TorConfig.objects.create(is_enabled=False)
        return config
    
    @action(detail=False, methods=['post'])
    def start(self, request):
        manager = TorManager()
        success = manager.start()
        if success:
            config = self.get_object_or_create_default()
            config.status = 'connected'
            config.is_enabled = True
            config.current_ip = manager.get_status().get('current_ip')
            config.save()
            return Response({'status': 'started', 'ip': config.current_ip})
        return Response({'status': 'error', 'message': 'Impossible de démarrer Tor'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def stop(self, request):
        manager = TorManager()
        success = manager.stop()
        if success:
            config = self.get_object_or_create_default()
            config.status = 'disconnected'
            config.is_enabled = False
            config.current_ip = None
            config.save()
            return Response({'status': 'stopped'})
        return Response({'status': 'error', 'message': 'Impossible d\'arrêter Tor'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def renew(self, request):
        manager = TorManager()
        success = manager.renew_identity()
        if success:
            status_info = manager.get_status()
            config = self.get_object_or_create_default()
            config.current_ip = status_info.get('current_ip')
            config.save()
            return Response({'status': 'renewed', 'ip': status_info.get('current_ip')})
        return Response({'status': 'error', 'message': 'Impossible de renouveler l\'identité'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def status(self, request):
        manager = TorManager()
        status_info = manager.get_status()
        
        config = TorConfig.objects.first()
        if config:
            config.status = 'connected' if status_info.get('status') == 'active' else 'disconnected'
            config.current_ip = status_info.get('current_ip')
            config.save()
            
        return Response(status_info)
