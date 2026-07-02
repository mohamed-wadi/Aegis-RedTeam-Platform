import csv
from apps.targets.models import Target

class CSVReportGenerator:
    """Générateur de rapport d'audit de sécurité au format CSV"""
    
    def __init__(self, target: Target, output_path: str):
        self.target = target
        self.output_path = output_path
        
    def generate(self):
        last_audit = self.target.get_last_audit()
        vulns = last_audit.vulnerabilities.all() if last_audit else []
        
        with open(self.output_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Écrire l'en-tête
            writer.writerow(['ID', 'Nom', 'Sévérité', 'Statut', 'URL Affectée', 'Paramètre', 'Description', 'Correction'])
            
            # Écrire les lignes
            for idx, v in enumerate(vulns, start=1):
                writer.writerow([
                    idx,
                    v.name,
                    v.get_severity_display(),
                    v.get_status_display(),
                    v.affected_url,
                    v.affected_parameter or '',
                    v.description,
                    v.remediation
                ])
