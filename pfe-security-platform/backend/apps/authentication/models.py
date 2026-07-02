from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    """Extension du modèle User avec rôle et informations supplémentaires"""
    
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('auditor', 'Auditeur'),
        ('viewer', 'Observateur'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='auditor')
    company = models.CharField(max_length=255, blank=True, null=True, verbose_name="Entreprise")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    bio = models.TextField(blank=True, null=True, verbose_name="Biographie")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)
    is_stealth_default = models.BooleanField(default=False, help_text="Activer le mode furtif par défaut")
    
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"
    
    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_auditor(self):
        return self.role in ['admin', 'auditor']
    
    def can_write(self):
        return self.role in ['admin', 'auditor']


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Crée automatiquement un UserProfile à la création d'un User"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Sauvegarde le UserProfile quand le User est sauvegardé"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
