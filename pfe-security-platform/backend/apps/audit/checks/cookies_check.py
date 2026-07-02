from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict

class CookiesCheck(BaseCheck):
    """
    Vérifie la configuration de sécurité des cookies.
    """
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        
        response = self._make_request(self.target_url)
        if response is None:
            return []
        
        cookies = response.headers.get('Set-Cookie', '')
        if not cookies:
            return [{
                'name': 'Aucun cookie défini',
                'description': 'Aucun cookie de session trouvé dans la réponse.',
                'severity': 'info',
                'affected_url': self.target_url,
                'evidence': 'Pas de Set-Cookie dans les headers',
                'remediation': 'Si l\'application utilise des sessions, vérifier la configuration.',
                'reference_urls': [],
                'check_name': 'cookies_check'
            }]
        
        # Séparer les cookies multiples
        cookie_list = []
        for cookie in cookies.split('\n'):
            cookie = cookie.strip()
            if cookie:
                cookie_list.append(cookie)
        
        # Analyser chaque cookie
        for idx, cookie_header in enumerate(cookie_list):
            cookie_name = cookie_header.split('=')[0] if '=' in cookie_header else f'cookie_{idx}'
            
            # Vérifier Secure
            if 'Secure' not in cookie_header:
                vulnerabilities.append({
                    'name': f'Cookie "{cookie_name}" sans attribut Secure',
                    'description': 'Le cookie peut être transmis en clair via HTTP.',
                    'severity': 'high',
                    'affected_url': self.target_url,
                    'evidence': f'Cookie: {cookie_header[:80]}... manque Secure',
                    'remediation': 'Ajouter le flag Secure à tous les cookies de session.',
                    'reference_urls': ['https://owasp.org/www-community/controls/SecureFlag'],
                    'check_name': 'cookies_check'
                })
            
            # Vérifier HttpOnly
            if 'HttpOnly' not in cookie_header:
                vulnerabilities.append({
                    'name': f'Cookie "{cookie_name}" sans attribut HttpOnly',
                    'description': 'Le cookie est accessible via JavaScript (XSS).',
                    'severity': 'medium',
                    'affected_url': self.target_url,
                    'evidence': f'Cookie: {cookie_header[:80]}... manque HttpOnly',
                    'remediation': 'Ajouter le flag HttpOnly aux cookies de session.',
                    'reference_urls': ['https://owasp.org/www-community/controls/HttpOnly'],
                    'check_name': 'cookies_check'
                })
            
            # Vérifier SameSite
            if 'SameSite' not in cookie_header:
                vulnerabilities.append({
                    'name': f'Cookie "{cookie_name}" sans attribut SameSite',
                    'description': 'Vulnérable aux attaques CSRF.',
                    'severity': 'low',
                    'affected_url': self.target_url,
                    'evidence': f'Cookie: {cookie_header[:80]}... manque SameSite',
                    'remediation': 'Ajouter SameSite=Lax ou SameSite=Strict.',
                    'reference_urls': ['https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie/SameSite'],
                    'check_name': 'cookies_check'
                })
            elif 'SameSite=None' in cookie_header and 'Secure' not in cookie_header:
                vulnerabilities.append({
                    'name': f'Cookie "{cookie_name}" SameSite=None sans Secure',
                    'description': 'SameSite=None nécessite Secure pour fonctionner.',
                    'severity': 'high',
                    'affected_url': self.target_url,
                    'evidence': 'SameSite=None sans Secure flag',
                    'remediation': 'Ajouter Secure si SameSite=None.',
                    'reference_urls': [],
                    'check_name': 'cookies_check'
                })
        
        return vulnerabilities
