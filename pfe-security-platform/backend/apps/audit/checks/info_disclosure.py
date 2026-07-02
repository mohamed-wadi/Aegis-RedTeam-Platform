from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict
import re

class InfoDisclosureCheck(BaseCheck):
    """
    Vérifie les divulgations d'information.
    """
    
    SENSITIVE_PATTERNS = [
        (r'[\w\.-]+@[\w\.-]+\.\w+', 'Adresse email'),
        (r'(?:\d{1,3}\.){3}\d{1,3}', 'Adresse IP'),
        (r'(?i)password\s*[:=]\s*\S+', 'Mot de passe'),
        (r'(?i)(?:api[_-]?key|apikey)\s*[:=]\s*\S+', 'Clé API'),
        (r'(?i)(?:secret|token)\s*[:=]\s*\S+', 'Secret/Token'),
        (r'AKIA[0-9A-Z]{16}', 'Clé AWS Access Key'),
        (r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----', 'Clé privée'),
        (r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}', 'JWT Token'),
    ]
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        
        response = self._make_request(self.target_url)
        if response is None:
            return []
        
        # 1. Vérifier X-Powered-By
        xpb = response.headers.get('X-Powered-By', '')
        if xpb:
            vulnerabilities.append({
                'name': f'Divulgation via X-Powered-By: {xpb}',
                'description': 'L\'en-tête X-Powered-By divulgue la technologie utilisée.',
                'severity': 'low',
                'affected_url': self.target_url,
                'evidence': f'X-Powered-By: {xpb}',
                'remediation': 'Supprimer ou masquer l\'en-tête X-Powered-By.',
                'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server'],
                'check_name': 'info_disclosure'
            })
        
        # 2. Vérifier /robots.txt
        robots_url = f"{self._get_base_domain()}/robots.txt"
        robots_response = self._make_request(robots_url)
        if robots_response and robots_response.status_code == 200:
            content = robots_response.text
            if 'Disallow:' in content:
                vulnerabilities.append({
                    'name': 'robots.txt accessible avec des chemins sensibles',
                    'description': 'robots.txt peut révéler des URLs sensibles.',
                    'severity': 'info',
                    'affected_url': robots_url,
                    'evidence': content[:300],
                    'remediation': 'Ne pas utiliser robots.txt pour cacher des pages sensibles.',
                    'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/01-Conduct_Search_Engine_Discovery_Reconnaissance'],
                    'check_name': 'info_disclosure'
                })
        
        # 3. Vérifier /.git/config
        git_url = f"{self._get_base_domain()}/.git/config"
        git_response = self._make_request(git_url)
        if git_response and git_response.status_code == 200 and 'repository' in git_response.text:
            vulnerabilities.append({
                'name': 'Dépôt Git exposé',
                'description': 'Le dossier .git est accessible, permettant de télécharger tout le code source.',
                'severity': 'critical',
                'affected_url': git_url,
                'evidence': 'Fichier .git/config accessible',
                'remediation': 'Supprimer le dossier .git du serveur de production ou le bloquer via la configuration.',
                'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/04-Review_Webpage_Content_Information_Leakage'],
                'check_name': 'info_disclosure'
            })
        
        # 4. Vérifier /.env
        env_url = f"{self._get_base_domain()}/.env"
        env_response = self._make_request(env_url)
        if env_response and env_response.status_code == 200 and 'APP_' in env_response.text:
            vulnerabilities.append({
                'name': 'Fichier .env exposé',
                'description': 'Le fichier .env contenant des variables sensibles est accessible.',
                'severity': 'critical',
                'affected_url': env_url,
                'evidence': 'Fichier .env accessible avec variables d\'environnement',
                'remediation': 'Bloquer l\'accès au fichier .env via la configuration du serveur.',
                'reference_urls': [],
                'check_name': 'info_disclosure'
            })
        
        # 5. Analyser le corps de la réponse pour des patterns sensibles
        if response.text:
            for pattern, description in self.SENSITIVE_PATTERNS:
                matches = re.findall(pattern, response.text)
                if matches:
                    # Limiter aux 3 premiers matches
                    matches = matches[:3]
                    vulnerabilities.append({
                        'name': f'Information sensible détectée: {description}',
                        'description': f'{len(matches)} occurrence(s) de {description} trouvée(s) dans le code source.',
                        'severity': 'medium',
                        'affected_url': self.target_url,
                        'evidence': f'Pattern trouvé: {", ".join(matches[:2])}',
                        'remediation': f'Supprimer les {description} du code source exposé.',
                        'reference_urls': [],
                        'check_name': 'info_disclosure'
                    })
        
        # 6. Vérifier les commentaires HTML
        html_comments = re.findall(r'<!--(.*?)-*-->', response.text, re.DOTALL)
        sensitive_comments = [
            comment.strip() for comment in html_comments
            if any(word in comment.lower() for word in ['todo', 'fixme', 'password', 'secret', 'admin', 'debug', 'test'])
        ]
        if sensitive_comments:
            vulnerabilities.append({
                'name': 'Commentaires HTML avec informations sensibles',
                'description': f'{len(sensitive_comments)} commentaire(s) contenant des mots-clés sensibles.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': '\n'.join(sensitive_comments[:3]),
                'remediation': 'Supprimer les commentaires de debug et les informations sensibles du code HTML.',
                'reference_urls': [],
                'check_name': 'info_disclosure'
            })
        
        return vulnerabilities
