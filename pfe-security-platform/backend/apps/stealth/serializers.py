from rest_framework import serializers
from .models import ProxyConfig, TorConfig

class ProxyConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProxyConfig
        fields = '__all__'


class TorConfigSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = TorConfig
        fields = '__all__'
        read_only_fields = ['status', 'current_ip', 'country']
