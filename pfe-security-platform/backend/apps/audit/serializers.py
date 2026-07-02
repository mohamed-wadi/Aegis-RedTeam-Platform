from rest_framework import serializers
from .models import Audit, Vulnerability, ExploitSuggestion

class VulnerabilitySerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    severity_color = serializers.SerializerMethodField()
    
    class Meta:
        model = Vulnerability
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'audit']
    
    def get_severity_color(self, obj):
        return obj.get_severity_color()


class ExploitSuggestionSerializer(serializers.ModelSerializer):
    difficulty_display = serializers.CharField(source='get_difficulty_display', read_only=True)
    risk_display = serializers.CharField(source='get_risk_display', read_only=True)
    
    class Meta:
        model = ExploitSuggestion
        fields = '__all__'


class AuditSerializer(serializers.ModelSerializer):
    vulnerabilities = VulnerabilitySerializer(many=True, read_only=True)
    target_name = serializers.CharField(source='target.name', read_only=True)
    target_url = serializers.CharField(source='target.url', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    risk_level_display = serializers.SerializerMethodField()
    duration_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = Audit
        fields = [
            'id', 'target', 'target_name', 'target_url', 'status',
            'started_at', 'completed_at', 'duration_seconds', 'duration_formatted',
            'security_score', 'risk_level', 'risk_level_display',
            'summary', 'vulnerabilities',
            'created_by', 'created_by_username'
        ]
        read_only_fields = ['id', 'started_at', 'completed_at', 'duration_seconds', 'security_score', 'risk_level']
    
    def get_risk_level_display(self, obj):
        if obj.risk_level:
            risk_display = {
                'critical': 'Critique',
                'high': 'Élevé',
                'medium': 'Moyen',
                'low': 'Faible',
                'info': 'Information',
            }
            return risk_display.get(obj.risk_level, obj.risk_level)
        return None
    
    def get_duration_formatted(self, obj):
        if obj.duration_seconds:
            minutes = obj.duration_seconds // 60
            seconds = obj.duration_seconds % 60
            if minutes > 0:
                return f"{minutes}m {seconds}s"
            return f"{seconds}s"
        return None
