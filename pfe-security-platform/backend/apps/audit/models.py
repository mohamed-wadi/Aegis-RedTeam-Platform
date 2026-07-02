from django.db import models
from django.contrib.auth.models import User
from apps.targets.models import Target

class Audit(models.Model):
    """Session d'audit de sécurité"""
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('running', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
    ]
    
    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='audits', verbose_name="Cible")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="Début")
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name="Fin")
    duration_seconds = models.IntegerField(blank=True, null=True, verbose_name="Durée (secondes)")
    security_score = models.IntegerField(blank=True, null=True, verbose_name="Score de sécurité (0-100)")
    risk_level = models.CharField(max_length=20, blank=True, null=True, verbose_name="Niveau de risque")
    summary = models.TextField(blank=True, null=True, verbose_name="Résumé")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Créé par")
    
    class Meta:
        ordering = ['-started_at']
        verbose_name = "Audit"
        verbose_name_plural = "Audits"
    
    def __str__(self):
        return f"Audit {self.target.name} - {self.started_at.strftime('%d/%m/%Y %H:%M')}"
    
    def calculate_risk_level(self):
        """Calcule le niveau de risque basé sur les vulnérabilités"""
        vulns = self.vulnerabilities.all()
        
        if vulns.filter(severity='critical').exists():
            return 'critical'
        if vulns.filter(severity='high').exists():
            return 'high'
        if vulns.filter(severity='medium').exists():
            return 'medium'
        if vulns.filter(severity='low').exists():
            return 'low'
        return 'info'
    
    def calculate_score(self):
        """Calcule le score de sécurité (0-100) basé sur les vulnérabilités"""
        vulns = self.vulnerabilities.all()
        if not vulns:
            return 100
        
        severity_weights = {
            'critical': 0,
            'high': 25,
            'medium': 50,
            'low': 75,
            'info': 90,
        }
        
        total_weight = sum(severity_weights.get(v.severity, 50) for v in vulns)
        average = total_weight / len(vulns)
        return int(average)


class Vulnerability(models.Model):
    """Vulnérabilité détectée lors d'un audit"""
    
    SEVERITY_CHOICES = [
        ('critical', 'Critique'),
        ('high', 'Élevée'),
        ('medium', 'Moyenne'),
        ('low', 'Faible'),
        ('info', 'Information'),
    ]
    
    STATUS_CHOICES = [
        ('confirmed', 'Confirmée'),
        ('potential', 'Potentielle'),
        ('false_positive', 'Faux positif'),
    ]
    
    audit = models.ForeignKey(Audit, on_delete=models.CASCADE, related_name='vulnerabilities', verbose_name="Audit")
    name = models.CharField(max_length=512, verbose_name="Nom")
    description = models.TextField(verbose_name="Description")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium', verbose_name="Sévérité")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='potential', verbose_name="Statut")
    cvss_score = models.DecimalField(max_digits=3, decimal_places=1, blank=True, null=True, verbose_name="Score CVSS")
    cvss_vector = models.CharField(max_length=255, blank=True, null=True, verbose_name="Vecteur CVSS")
    cve_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="CVE")
    affected_url = models.URLField(max_length=1024, blank=True, null=True, verbose_name="URL affectée")
    affected_parameter = models.CharField(max_length=255, blank=True, null=True, verbose_name="Paramètre affecté")
    evidence = models.TextField(blank=True, null=True, verbose_name="Preuve")
    remediation = models.TextField(verbose_name="Recommandation de correction")
    reference_urls = models.JSONField(default=list, blank=True, verbose_name="Références")
    check_name = models.CharField(max_length=255, verbose_name="Nom du check")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    
    class Meta:
        ordering = ['-severity', 'name']
        verbose_name = "Vulnérabilité"
        verbose_name_plural = "Vulnérabilités"
    
    def __str__(self):
        return f"[{self.get_severity_display()}] {self.name}"
    
    def get_severity_color(self):
        colors = {
            'critical': '#ff4757',
            'high': '#ff6348',
            'medium': '#ffa502',
            'low': '#2ed573',
            'info': '#1e90ff',
        }
        return colors.get(self.severity, '#ffffff')
    
    def get_exploit_suggestions(self):
        """Récupère les suggestions d'exploitation pour ce type de vulnérabilité"""
        return ExploitSuggestion.objects.filter(vulnerability_type=self.check_name)


class ExploitSuggestion(models.Model):
    """Suggestion d'exploitation pour un type de vulnérabilité"""
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Facile'),
        ('medium', 'Moyen'),
        ('hard', 'Difficile'),
    ]
    
    RISK_CHOICES = [
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
    ]
    
    vulnerability_type = models.CharField(
        max_length=255,
        verbose_name="Type de vulnérabilité",
        help_text="Correspond au check_name de Vulnerability"
    )
    title = models.CharField(max_length=512, verbose_name="Titre")
    description = models.TextField(verbose_name="Description de la technique")
    command_template = models.TextField(
        verbose_name="Template de commande",
        help_text="Utilise {target_url}, {target_ip}, {affected_url}, {parameter}, {attacker_ip}"
    )
    tool = models.CharField(max_length=255, blank=True, null=True, verbose_name="Outil")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium', verbose_name="Difficulté")
    risk = models.CharField(max_length=20, choices=RISK_CHOICES, default='medium', verbose_name="Risque")
    mitre_technique_id = models.CharField(max_length=20, blank=True, null=True, verbose_name="MITRE ATT&CK ID")
    mitre_technique_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="MITRE ATT&CK Technique")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Suggestion d'exploitation"
        verbose_name_plural = "Suggestions d'exploitation"
        ordering = ['vulnerability_type', 'difficulty']
    
    def __str__(self):
        return f"[{self.vulnerability_type}] {self.title}"
    
    def format_command(self, target_url='', target_ip='', affected_url='', parameter='', attacker_ip='192.168.122.10'):
        """Substitue les variables dans le template de commande"""
        return self.command_template.format(
            target_url=target_url or '',
            target_ip=target_ip or '',
            affected_url=affected_url or '',
            parameter=parameter or '',
            attacker_ip=attacker_ip or '192.168.122.10'
        )
