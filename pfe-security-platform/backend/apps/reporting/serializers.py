from rest_framework import serializers
from .models import Report

class ReportSerializer(serializers.ModelSerializer):
    target_name = serializers.CharField(source='target.name', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Report
        fields = [
            'id', 'target', 'target_name', 'report_type', 'status',
            'file_path', 'created_by', 'created_by_username', 'created_at'
        ]
        read_only_fields = ['id', 'status', 'file_path', 'created_by', 'created_at']
