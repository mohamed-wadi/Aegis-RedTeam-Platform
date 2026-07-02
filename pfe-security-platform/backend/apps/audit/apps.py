from django.apps import AppConfig
from django.db.models.signals import post_migrate

class AuditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.audit'

    def ready(self):
        post_migrate.connect(insert_default_suggestions, sender=self)

def insert_default_suggestions(sender, **kwargs):
    from apps.audit.models import ExploitSuggestion
    from apps.audit.exploit_suggestions import EXPLOIT_SUGGESTIONS_DATA
    
    try:
        if ExploitSuggestion.objects.count() == 0:
            suggestions = []
            for item in EXPLOIT_SUGGESTIONS_DATA:
                suggestions.append(ExploitSuggestion(
                    vulnerability_type=item['vulnerability_type'],
                    title=item['title'],
                    description=item['description'],
                    command_template=item['command_template'],
                    tool=item.get('tool', ''),
                    difficulty=item.get('difficulty', 'medium'),
                    risk=item.get('risk', 'medium'),
                    mitre_technique_id=item.get('mitre_technique_id', ''),
                    mitre_technique_name=item.get('mitre_technique_name', '')
                ))
            ExploitSuggestion.objects.bulk_create(suggestions)
            print("=== Default exploit suggestions loaded successfully ===")
    except Exception as e:
        # Peut échouer si la table n'est pas encore créée lors de la première migration
        pass
