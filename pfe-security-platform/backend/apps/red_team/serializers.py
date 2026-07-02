from rest_framework import serializers
from .models import MitreMapping, AttackChain

class MitreMappingSerializer(serializers.ModelSerializer):
    phase_display = serializers.CharField(source='get_phase_display', read_only=True)
    
    class Meta:
        model = MitreMapping
        fields = '__all__'


class AttackChainSerializer(serializers.ModelSerializer):
    target_name = serializers.CharField(source='target.name', read_only=True)
    
    class Meta:
        model = AttackChain
        fields = '__all__'
        read_only_fields = ['id', 'created_at']
