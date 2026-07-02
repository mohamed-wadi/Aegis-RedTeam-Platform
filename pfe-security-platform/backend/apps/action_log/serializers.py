from rest_framework import serializers
from .models import ActionLog

class ActionLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    target_name = serializers.CharField(source='target.name', read_only=True)
    
    class Meta:
        model = ActionLog
        fields = [
            'id', 'user', 'username', 'action_type', 'description',
            'target', 'target_name', 'ip_address', 'user_agent', 'created_at'
        ]
