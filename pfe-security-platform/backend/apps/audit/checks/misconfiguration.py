from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict

class MisconfigurationCheck(BaseCheck):
    """
    Vérifie les mauvaises configurations.
    """
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        
        # 1. Tester les méthodes HTTP avec OPTIONS
        response = self._make_request(self.target_url, method='OPTIONS')
        if response and response.status_code == 200:
            allow = response.headers.get('Allow', '')
            dangerous_methods = ['PUT', 'DELETE', 'TRACE', 'CONNECT', 'PATCH']
            for method in dangerous_methods:
                if method in allow.upper():
                    vulnerabilities.append({
                        'name': f'Méthode HTTP dangereuse autorisée: {method}',
                        'description': f'Le serveur accepte la méthode {method} qui peut permettre des modifications non autorisées.',
                        'severity': 'medium',
                        'affected_url': self.target_url,
                        'evidence': f'Allow: {allow}',
                        'remediation': f'Désactiver la méthode {method} sur le serveur.',
                        'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/02-Configuration_and_Deployment_Management_Testing/06-Test_HTTP_Methods'],
                        'check_name': 'misconfiguration'
                    })
        
        # 2. Tester PUT sur un chemin
        put_url = f"{self._get_base_domain()}/test_put_{id(self)}.txt"
        put_response = self._make_request(put_url, method='PUT', data='test')
        if put_response and put_response.status_code in [200, 201, 204]:
            vulnerabilities.append({
                'name': 'Méthode PUT autorisée pour l\'écriture de fichiers',
                'description': 'Il est possible d\'uploader des fichiers via PUT sur le serveur.',
                'severity': 'high',
                'affected_url': self.target_url,
                'evidence': f'PUT {put_url} → HTTP {put_response.status_code}',
                'remediation': 'Désactiver la méthode PUT ou la restreindre.',
                'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/02-Configuration_and_Deployment_Management_Testing/06-Test_HTTP_Methods'],
                'check_name': 'misconfiguration'
            })
        
        # 3. Vérifier Content-Type
        response = self._make_request(self.target_url)
        if response:
            content_type = response.headers.get('Content-Type', '')
            if not content_type:
                vulnerabilities.append({
                    'name': 'En-tête Content-Type manquant',
                    'description': 'Le Content-Type n\'est pas spécifié dans la réponse.',
                    'severity': 'low',
                    'affected_url': self.target_url,
                    'evidence': 'Content-Type absent',
                    'remediation': 'Toujours spécifier un Content-Type approprié.',
                    'reference_urls': [],
                    'check_name': 'misconfiguration'
                })
            elif 'text/html' in content_type and 'charset' not in content_type.lower():
                vulnerabilities.append({
                    'name': 'Charset manquant dans Content-Type',
                    'description': 'L\'encodage des caractères n\'est pas spécifié.',
                    'severity': 'low',
                    'affected_url': self.target_url,
                    'evidence': f'Content-Type: {content_type} (sans charset)',
                    'remediation': 'Ajouter charset=utf-8 au Content-Type.',
                    'reference_urls': [],
                    'check_name': 'misconfiguration'
                })
        
        # 4. Vérifier Cache-Control
        if response:
            cache_control = response.headers.get('Cache-Control', '')
            if not cache_control:
                vulnerabilities.append({
                    'name': 'En-tête Cache-Control manquant',
                    'description': 'Le comportement de cache n\'est pas défini.',
                    'severity': 'low',
                    'affected_url': self.target_url,
                    'evidence': 'Cache-Control absent',
                    'remediation': 'Ajouter Cache-Control: no-cache, no-store, must-revalidate pour les pages sensibles.',
                    'reference_urls': [],
                    'check_name': 'misconfiguration'
                })
        
        # 5. Vérifier les formulaires sans CSRF
        if response and 'form' in response.text.lower():
            import re
            forms = re.findall(r'<form[^>]*>', response.text, re.IGNORECASE)
            for form in forms:
                if 'csrf' not in form.lower() and 'token' not in form.lower():
                    # Extraire l'action du formulaire
                    action_match = re.search(r'action=["\']([^"\']+)["\']', form)
                    action = action_match.group(1) if action_match else 'inconnue'
                    
                    vulnerabilities.append({
                        'name': f'Formulaire sans token CSRF: {action}',
                        'description': 'Un formulaire ne contient pas de protection CSRF.',
                        'severity': 'high',
                        'affected_url': self.target_url,
                        'evidence': f'Formulaire action={action} sans champ CSRF',
                        'remediation': 'Ajouter un token CSRF à tous les formulaires.',
                        'reference_urls': ['https://owasp.org/www-community/attacks/csrf'],
                        'check_name': 'misconfiguration'
                    })
                    break  # Un seul avertissement par page
        
        return vulnerabilities
