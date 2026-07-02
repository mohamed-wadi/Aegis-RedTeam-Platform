from rest_framework import serializers
from .models import DiscoveryResult, Port, Technology

class PortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Port
        fields = '__all__'
        read_only_fields = ['id', 'discovery']


class TechnologySerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Technology
        fields = '__all__'
        read_only_fields = ['id', 'discovery']


class DiscoveryResultSerializer(serializers.ModelSerializer):
    ports = PortSerializer(many=True, read_only=True)
    technologies = TechnologySerializer(many=True, read_only=True)
    target_name = serializers.CharField(source='target.name', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    duration_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = DiscoveryResult
        fields = [
            'id', 'target', 'target_name', 'status',
            'started_at', 'completed_at', 'duration_seconds', 'duration_formatted',
            'raw_output', 'error_message',
            'ports', 'technologies',
            'created_by', 'created_by_username'
        ]
        read_only_fields = ['id', 'started_at', 'completed_at', 'duration_seconds']
    
    def get_duration_formatted(self, obj):
        if obj.duration_seconds:
            minutes = obj.duration_seconds // 60
            seconds = obj.duration_seconds % 60
            if minutes > 0:
                return f"{minutes}m {seconds}s"
            return f"{seconds}s"
        return None
