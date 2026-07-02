from django.db import models
from django.contrib.auth.models import User
from apps.targets.models import Target

class Report(models.Model):
    """Fichier de rapport d'audit de sécurité généré"""
    
    TYPE_CHOICES = [
        ('pdf', 'Portable Document Format (PDF)'),
        ('csv', 'Comma-Separated Values (CSV)'),
        ('json', 'JavaScript Object Notation (JSON)'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('running', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
    ]
    
    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='pdf', verbose_name="Format")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    file_path = models.CharField(max_length=1024, blank=True, null=True, verbose_name="Chemin du fichier")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Rapport"
        verbose_name_plural = "Rapports"
        
    def __str__(self):
        return f"Rapport {self.report_type.upper()} - {self.target.name} - {self.created_at.strftime('%d/%m/%Y %H:%M')}"
