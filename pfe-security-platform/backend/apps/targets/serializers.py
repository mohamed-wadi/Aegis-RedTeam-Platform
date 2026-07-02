from rest_framework import serializers
from .models import Target

class TargetSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    tag_list = serializers.SerializerMethodField()
    last_audit_score = serializers.SerializerMethodField()
    vulnerability_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Target
        fields = [
            'id', 'name', 'url', 'ip_address', 'port', 'description',
            'target_type', 'tags', 'tag_list', 'is_active',
            'created_by', 'created_by_username',
            'created_at', 'updated_at',
            'last_audit_score', 'vulnerability_count'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_tag_list(self, obj):
        return obj.get_tag_list()
    
    def get_last_audit_score(self, obj):
        last_audit = obj.get_last_audit()
        if last_audit and last_audit.security_score is not None:
            return {
                'score': last_audit.security_score,
                'date': last_audit.created_at,
                'risk_level': last_audit.risk_level
            }
        return None
    
    def get_vulnerability_count(self, obj):
        return obj.get_vulnerability_count()
    
    def validate_url(self, value):
        """Vérifie que l'URL est valide"""
        if not value.startswith(('http://', 'https://')):
            value = 'https://' + value
        return value
