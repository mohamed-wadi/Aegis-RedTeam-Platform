from rest_framework import serializers
from .models import WazuhConfig, WazuhAlert

class WazuhConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = WazuhConfig
        fields = '__all__'


class WazuhAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = WazuhAlert
        fields = '__all__'
