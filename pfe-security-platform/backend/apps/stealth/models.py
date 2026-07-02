from django.db import models

class ProxyConfig(models.Model):
    """Configuration des proxys"""
    
    PROTOCOL_CHOICES = [
        ('http', 'HTTP'),
        ('socks4', 'SOCKS4'),
        ('socks5', 'SOCKS5'),
    ]
    
    name = models.CharField(max_length=255)
    protocol = models.CharField(max_length=20, choices=PROTOCOL_CHOICES, default='socks5')
    host = models.CharField(max_length=255)
    port = models.IntegerField()
    username = models.CharField(max_length=255, blank=True, null=True)
    password = models.CharField(max_length=255, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=False)
    latency_ms = models.IntegerField(default=0)
    last_tested = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Configuration proxy"
        verbose_name_plural = "Configurations proxy"
    
    def __str__(self):
        return f"{self.protocol}://{self.host}:{self.port}"


class TorConfig(models.Model):
    """Configuration Tor"""
    
    STATUS_CHOICES = [
        ('disconnected', 'Déconnecté'),
        ('connecting', 'Connexion en cours'),
        ('connected', 'Connecté'),
        ('error', 'Erreur'),
    ]
    
    is_enabled = models.BooleanField(default=False)
    tor_socks_port = models.IntegerField(default=9050)
    tor_control_port = models.IntegerField(default=9051)
    tor_password = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='disconnected')
    current_ip = models.GenericIPAddressField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    new_circuit_interval = models.IntegerField(default=300)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuration Tor"
        verbose_name_plural = "Configurations Tor"
    
    def __str__(self):
        return f"Tor {'activé' if self.is_enabled else 'désactivé'} - {self.current_ip or 'N/A'}"
