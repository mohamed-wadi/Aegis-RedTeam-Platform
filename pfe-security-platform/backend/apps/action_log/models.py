from django.db import models
from django.contrib.auth.models import User
from apps.targets.models import Target

class ActionLog(models.Model):
    """Journal de toutes les actions utilisateur ou système"""
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action_type = models.CharField(max_length=100, verbose_name="Type d'action")
    description = models.TextField(verbose_name="Description")
    target = models.ForeignKey(Target, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="Adresse IP")
    user_agent = models.TextField(blank=True, null=True, verbose_name="User-Agent")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Journal d'action"
        verbose_name_plural = "Journaux d'actions"
        
    def __str__(self):
        username = self.user.username if self.user else "Système"
        return f"{self.created_at.strftime('%d/%m %H:%M')} - {username} - {self.action_type}"
