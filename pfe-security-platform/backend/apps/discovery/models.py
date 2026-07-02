from django.db import models
from django.contrib.auth.models import User
from apps.targets.models import Target

class DiscoveryResult(models.Model):
    """Résultat d'un scan de découverte"""
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('running', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
    ]
    
    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='discovery_results')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="Début")
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name="Fin")
    duration_seconds = models.IntegerField(blank=True, null=True, verbose_name="Durée (secondes)")
    raw_output = models.TextField(blank=True, null=True, verbose_name="Sortie brute")
    error_message = models.TextField(blank=True, null=True, verbose_name="Message d'erreur")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        ordering = ['-started_at']
        verbose_name = "Résultat de découverte"
        verbose_name_plural = "Résultats de découverte"
    
    def __str__(self):
        return f"Découverte {self.target.name} - {self.get_status_display()}"


class Port(models.Model):
    """Port détecté lors d'un scan"""
    
    PROTOCOL_CHOICES = [
        ('tcp', 'TCP'),
        ('udp', 'UDP'),
    ]
    
    discovery = models.ForeignKey(DiscoveryResult, on_delete=models.CASCADE, related_name='ports')
    port_number = models.IntegerField(verbose_name="Numéro de port")
    protocol = models.CharField(max_length=10, choices=PROTOCOL_CHOICES, default='tcp', verbose_name="Protocole")
    state = models.CharField(max_length=50, verbose_name="État")
    service_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="Service")
    service_version = models.CharField(max_length=255, blank=True, null=True, verbose_name="Version")
    service_product = models.CharField(max_length=255, blank=True, null=True, verbose_name="Produit")
    banner = models.TextField(blank=True, null=True, verbose_name="Bannière")
    
    class Meta:
        unique_together = ['discovery', 'port_number', 'protocol']
        ordering = ['port_number']
        verbose_name = "Port"
        verbose_name_plural = "Ports"
    
    def __str__(self):
        return f"{self.port_number}/{self.protocol} ({self.service_name or self.state})"


class Technology(models.Model):
    """Technologie web détectée"""
    
    CATEGORY_CHOICES = [
        ('webserver', 'Serveur Web'),
        ('framework', 'Framework'),
        ('frontend', 'Frontend'),
        ('cms', 'CMS'),
        ('database', 'Base de données'),
        ('language', 'Langage'),
        ('cdn', 'CDN/Proxy'),
        ('analytics', 'Analytics'),
        ('other', 'Autre'),
    ]
    
    discovery = models.ForeignKey(DiscoveryResult, on_delete=models.CASCADE, related_name='technologies')
    name = models.CharField(max_length=255, verbose_name="Nom")
    version = models.CharField(max_length=255, blank=True, null=True, verbose_name="Version")
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, blank=True, null=True, verbose_name="Catégorie")
    confidence = models.IntegerField(default=100, verbose_name="Confiance (%)")
    
    class Meta:
        verbose_name = "Technologie"
        verbose_name_plural = "Technologies"
    
    def __str__(self):
        return f"{self.name} {self.version or ''} ({self.get_category_display()})"
