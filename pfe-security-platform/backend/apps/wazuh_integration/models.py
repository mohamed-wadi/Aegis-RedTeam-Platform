from django.db import models

class WazuhConfig(models.Model):
    """Configuration de connexion à l'API Wazuh Manager"""
    
    api_url = models.URLField(default="https://192.168.122.30:55000", verbose_name="URL API Wazuh")
    username = models.CharField(max_length=255, default="wazuh-wui", verbose_name="Utilisateur")
    password = models.CharField(max_length=255, default="admin", verbose_name="Mot de passe")
    verify_ssl = models.BooleanField(default=False, verbose_name="Vérifier le certificat SSL")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuration Wazuh"
        verbose_name_plural = "Configurations Wazuh"
        
    def __str__(self):
        return f"Wazuh Config - {self.api_url} ({'Active' if self.is_active else 'Inactive'})"


class WazuhAlert(models.Model):
    """Alerte de sécurité récupérée depuis le Wazuh Manager"""
    
    alert_id = models.CharField(max_length=100, unique=True, verbose_name="ID Alerte")
    rule_id = models.IntegerField(verbose_name="ID Règle")
    level = models.IntegerField(verbose_name="Niveau")
    description = models.TextField(verbose_name="Description")
    agent_id = models.CharField(max_length=50, verbose_name="ID Agent")
    agent_name = models.CharField(max_length=255, verbose_name="Nom Agent")
    full_log = models.TextField(blank=True, null=True, verbose_name="Log complet")
    timestamp = models.DateTimeField(verbose_name="Horodatage")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Alerte Wazuh"
        verbose_name_plural = "Alertes Wazuh"
        
    def __str__(self):
        return f"[Niveau {self.level}] {self.description} ({self.agent_name})"
