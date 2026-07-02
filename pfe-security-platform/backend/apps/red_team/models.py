from django.db import models
from apps.targets.models import Target

class MitreMapping(models.Model):
    """Mapping MITRE ATT&CK"""
    
    PHASE_CHOICES = [
        ('reconnaissance', 'Reconnaissance'),
        ('resource_development', 'Resource Development'),
        ('initial_access', 'Initial Access'),
        ('execution', 'Execution'),
        ('persistence', 'Persistence'),
        ('privilege_escalation', 'Privilege Escalation'),
        ('defense_evasion', 'Defense Evasion'),
        ('credential_access', 'Credential Access'),
        ('discovery', 'Discovery'),
        ('lateral_movement', 'Lateral Movement'),
        ('collection', 'Collection'),
        ('command_and_control', 'Command and Control'),
        ('exfiltration', 'Exfiltration'),
        ('impact', 'Impact'),
    ]
    
    phase = models.CharField(max_length=50, choices=PHASE_CHOICES)
    technique_id = models.CharField(max_length=20)
    technique_name = models.CharField(max_length=255)
    vulnerability_type = models.CharField(max_length=255)
    command_pattern = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Mapping MITRE ATT&CK"
        verbose_name_plural = "Mappings MITRE ATT&CK"
    
    def __str__(self):
        return f"{self.technique_id} - {self.technique_name}"


class AttackChain(models.Model):
    """Représente une suite ordonnée d'étapes d'attaque (kill chain)"""
    
    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='attack_chains')
    name = models.CharField(max_length=255, verbose_name="Nom de la chaîne")
    steps = models.JSONField(default=list, help_text="Liste ordonnée d'étapes d'attaque")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Chaîne d'attaque"
        verbose_name_plural = "Chaînes d'attaque"
        
    def __str__(self):
        return f"{self.name} - {self.target.name}"
