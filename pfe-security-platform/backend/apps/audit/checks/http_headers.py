from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict

class HTTPHeadersCheck(BaseCheck):
    """
    Vérifie la présence et la configuration des en-têtes HTTP de sécurité.
    """
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        
        response = self._make_request(self.target_url, method='HEAD')
        if response is None:
            response = self._make_request(self.target_url, method='GET')
        
        if response is None:
            return [{
                'name': 'Cible inaccessible',
                'description': f'Impossible de se connecter à {self.target_url}',
                'severity': 'info',
                'affected_url': self.target_url,
                'evidence': 'Requête HTTP échouée',
                'remediation': 'Vérifier que la cible est en ligne et accessible',
                'reference_urls': [],
                'check_name': 'http_headers'
            }]
        
        headers = response.headers
        
        # 1. Content-Security-Policy
        csp = headers.get('Content-Security-Policy', '')
        if not csp:
            vulnerabilities.append({
                'name': 'En-tête Content-Security-Policy manquant',
                'description': 'Le CSP permet de prévenir les attaques XSS en contrôlant les sources autorisées à charger du contenu.',
                'severity': 'high',
                'affected_url': self.target_url,
                'evidence': 'Header CSP absent',
                'remediation': 'Ajouter un en-tête CSP. Exemple: default-src \'self\'; script-src \'self\'; object-src \'none\'.',
                'reference_urls': ['https://owasp.org/www-community/controls/Content_Security_Policy'],
                'check_name': 'http_headers'
            })
        elif "'unsafe-inline'" in csp or "'unsafe-eval'" in csp:
            vulnerabilities.append({
                'name': 'CSP autorise unsafe-inline ou unsafe-eval',
                'description': 'Les mots-clés unsafe-inline et unsafe-eval dans le CSP réduisent son efficacité contre les XSS.',
                'severity': 'high',
                'affected_url': self.target_url,
                'evidence': f'CSP contient unsafe-inline ou unsafe-eval: {csp[:100]}...',
                'remediation': 'Supprimer unsafe-inline et unsafe-eval du CSP. Utiliser des nonces ou des hashs.',
                'reference_urls': ['https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy'],
                'check_name': 'http_headers'
            })
        
        # 2. X-Content-Type-Options
        xcto = headers.get('X-Content-Type-Options', '')
        if not xcto:
            vulnerabilities.append({
                'name': 'En-tête X-Content-Type-Options manquant',
                'description': 'Cet en-tête empêche le navigateur d\'interpréter les fichiers MIME de manière incorrecte.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': 'Header X-Content-Type-Options absent',
                'remediation': 'Ajouter: X-Content-Type-Options: nosniff',
                'reference_urls': ['https://owasp.org/www-project-secure-headers/'],
                'check_name': 'http_headers'
            })
        
        # 3. X-Frame-Options
        xfo = headers.get('X-Frame-Options', '')
        if not xfo:
            vulnerabilities.append({
                'name': 'En-tête X-Frame-Options manquant',
                'description': 'Cet en-tête protège contre les attaques de clickjacking en empêchant l\'affichage dans un iframe.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': 'Header X-Frame-Options absent',
                'remediation': 'Ajouter: X-Frame-Options: DENY ou SAMEORIGIN',
                'reference_urls': ['https://owasp.org/www-community/attacks/Clickjacking'],
                'check_name': 'http_headers'
            })
        
        # 4. X-XSS-Protection
        xssp = headers.get('X-XSS-Protection', '')
        if not xssp:
            vulnerabilities.append({
                'name': 'En-tête X-XSS-Protection manquant',
                'description': 'Active le filtre XSS intégré du navigateur.',
                'severity': 'low',
                'affected_url': self.target_url,
                'evidence': 'Header X-XSS-Protection absent',
                'remediation': 'Ajouter: X-XSS-Protection: 1; mode=block',
                'reference_urls': ['https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-XSS-Protection'],
                'check_name': 'http_headers'
            })
        
        # 5. Strict-Transport-Security (HSTS)
        hsts = headers.get('Strict-Transport-Security', '')
        if not hsts:
            vulnerabilities.append({
                'name': 'En-tête Strict-Transport-Security manquant',
                'description': 'Le HSTS force les navigateurs à utiliser uniquement HTTPS.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': 'Header HSTS absent',
                'remediation': 'Ajouter: Strict-Transport-Security: max-age=31536000; includeSubDomains',
                'reference_urls': ['https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Strict_Transport_Security_Cheat_Sheet.html'],
                'check_name': 'http_headers'
            })
        elif 'max-age=0' in hsts:
            vulnerabilities.append({
                'name': 'HSTS configuré avec max-age=0',
                'description': 'max-age=0 désactive HSTS, exposant aux attaques de downgrade.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': f'HSTS avec max-age=0: {hsts}',
                'remediation': 'Utiliser max-age=31536000 minimum',
                'reference_urls': [],
                'check_name': 'http_headers'
            })
        
        # 6. Referrer-Policy
        referrer = headers.get('Referrer-Policy', '')
        if not referrer:
            vulnerabilities.append({
                'name': 'En-tête Referrer-Policy manquant',
                'description': 'Contrôle les informations de referer envoyées aux autres sites.',
                'severity': 'low',
                'affected_url': self.target_url,
                'evidence': 'Header Referrer-Policy absent',
                'remediation': 'Ajouter: Referrer-Policy: strict-origin-when-cross-origin',
                'reference_urls': ['https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referrer-Policy'],
                'check_name': 'http_headers'
            })
        
        # 7. Permissions-Policy
        permissions = headers.get('Permissions-Policy', '')
        if not permissions:
            vulnerabilities.append({
                'name': 'En-tête Permissions-Policy manquant',
                'description': 'Contrôle l\'utilisation des API navigateur (caméra, micro, etc.).',
                'severity': 'low',
                'affected_url': self.target_url,
                'evidence': 'Header Permissions-Policy absent',
                'remediation': 'Ajouter: Permissions-Policy: geolocation=(), microphone=(), camera=()',
                'reference_urls': ['https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Permissions-Policy'],
                'check_name': 'http_headers'
            })
        
        # 8. Divulgation Server
        server = headers.get('Server', '')
        if server:
            vulnerabilities.append({
                'name': 'Divulgation d\'information via l\'en-tête Server',
                'description': f'L\'en-tête Server divulgue: {server}. Cela facilite le ciblage d\'attaques.',
                'severity': 'info',
                'affected_url': self.target_url,
                'evidence': f'Server: {server}',
                'remediation': 'Masquer ou personnaliser l\'en-tête Server pour ne pas divulguer la version.',
                'reference_urls': ['https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server'],
                'check_name': 'http_headers'
            })
        
        # 9. CORS permissif
        acao = headers.get('Access-Control-Allow-Origin', '')
        if acao == '*':
            vulnerabilities.append({
                'name': 'CORS trop permissif (Access-Control-Allow-Origin: *)',
                'description': 'Tous les domaines peuvent effectuer des requêtes cross-origin.',
                'severity': 'medium',
                'affected_url': self.target_url,
                'evidence': 'Access-Control-Allow-Origin: *',
                'remediation': 'Restreindre l\'origine autorisée à des domaines spécifiques.',
                'reference_urls': ['https://owasp.org/www-community/attacks/CORS_OriginHeaderScrutiny'],
                'check_name': 'http_headers'
            })
        
        return vulnerabilities
