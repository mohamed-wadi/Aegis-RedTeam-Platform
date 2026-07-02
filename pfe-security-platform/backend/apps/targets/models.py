import socket
from urllib.parse import urlparse
from django.db import models
from django.contrib.auth.models import User

class Target(models.Model):
    """Cible à auditer"""
    
    TYPE_CHOICES = [
        ('webapp', 'Application Web'),
        ('api', 'API'),
        ('server', 'Serveur'),
        ('mobile', 'Application Mobile'),
        ('network', 'Équipement Réseau'),
    ]
    
    name = models.CharField(max_length=255, verbose_name="Nom de la cible")
    url = models.URLField(max_length=1024, verbose_name="URL")
    ip_address = models.GenericIPAddressField(
        verbose_name="Adresse IP",
        blank=True,
        null=True,
        help_text="Résolue automatiquement depuis l'URL si laissé vide"
    )
    port = models.IntegerField(default=443, verbose_name="Port")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    target_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='webapp', verbose_name="Type")
    tags = models.CharField(max_length=512, blank=True, null=True, verbose_name="Tags", help_text="Tags séparés par des virgules")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='targets', verbose_name="Créé par")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Cible"
        verbose_name_plural = "Cibles"
    
    def __str__(self):
        return f"{self.name} ({self.url})"
    
    def save(self, *args, **kwargs):
        """Résout l'adresse IP si elle n'est pas fournie"""
        if not self.ip_address and self.url:
            try:
                hostname = urlparse(self.url).hostname
                if hostname:
                    self.ip_address = socket.gethostbyname(hostname)
            except Exception:
                pass
        super().save(*args, **kwargs)
    
    def get_last_discovery(self):
        """Retourne le dernier résultat de découverte"""
        return self.discovery_results.order_by('-started_at').first()
    
    def get_last_audit(self):
        """Retourne le dernier audit effectué"""
        return self.audits.order_by('-started_at').first()
    
    def get_security_score(self):
        """Retourne le score de sécurité moyen"""
        scores = self.audits.filter(
            status='completed',
            security_score__isnull=False
        ).values_list('security_score', flat=True)
        if scores:
            return round(sum(scores) / len(scores), 1)
        return None
    
    def get_vulnerability_count(self):
        """Retourne le nombre total de vulnérabilités"""
        from apps.audit.models import Vulnerability
        return Vulnerability.objects.filter(audit__target=self).count()
    
    def get_critical_vulnerabilities(self):
        """Retourne les vulnérabilités critiques"""
        from apps.audit.models import Vulnerability
        return Vulnerability.objects.filter(
            audit__target=self,
            severity='critical'
        ).count()
    
    def get_tag_list(self):
        """Retourne la liste des tags"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
