import json
from apps.targets.models import Target
from django.utils import timezone

class JSONReportGenerator:
    """Générateur de rapport d'audit de sécurité au format JSON"""
    
    def __init__(self, target: Target, output_path: str):
        self.target = target
        self.output_path = output_path
        
    def generate(self):
        last_audit = self.target.get_last_audit()
        last_disc = self.target.get_last_discovery()
        
        vulns_data = []
        if last_audit:
            for v in last_audit.vulnerabilities.all():
                vulns_data.append({
                    'name': v.name,
                    'severity': v.severity,
                    'status': v.status,
                    'affected_url': v.affected_url,
                    'affected_parameter': v.affected_parameter,
                    'description': v.description,
                    'remediation': v.remediation,
                    'check_name': v.check_name
                })
                
        ports_data = []
        techs_data = []
        if last_disc:
            for p in last_disc.ports.all():
                ports_data.append({
                    'port_number': p.port_number,
                    'protocol': p.protocol,
                    'state': p.state,
                    'service_name': p.service_name,
                    'service_version': p.service_version,
                    'service_product': p.service_product
                })
            for t in last_disc.technologies.all():
                techs_data.append({
                    'name': t.name,
                    'category': t.category,
                    'version': t.version
                })
                
        report_data = {
            'target': {
                'name': self.target.name,
                'url': self.target.url,
                'ip_address': self.target.ip_address,
                'target_type': self.target.target_type,
            },
            'generated_at': timezone.now().isoformat(),
            'discovery': {
                'ports': ports_data,
                'technologies': techs_data
            },
            'audit': {
                'security_score': last_audit.security_score if last_audit else 100,
                'risk_level': last_audit.risk_level if last_audit else 'info',
                'vulnerabilities': vulns_data
            }
        }
        
        with open(self.output_path, mode='w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=4, ensure_ascii=False)
