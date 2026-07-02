from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict

class AdminPagesCheck(BaseCheck):
    """
    Détecte les pages d'administration et les chemins sensibles.
    """
    
    ADMIN_PATHS = [
        '/admin', '/administrator', '/admin.php', '/admin/',
        '/login', '/login.php', '/signin', '/sign-in',
        '/wp-admin', '/wp-login.php',
        '/phpmyadmin', '/pma', '/myadmin',
        '/manager', '/management', '/manage',
        '/panel', '/controlpanel', '/cp',
        '/backup', '/backups', '/dump',
        '/config', '/configuration', '/config.php',
        '/install', '/install.php', '/setup',
        '/api', '/api/v1', '/api/v2',
        '/swagger', '/api-docs', '/documentation',
        '/debug', '/test', '/tests',
        '/dev', '/development', '/staging',
        '/logs', '/log', '/error_log',
        '/server-status', '/server-info',
        '/shell', '/cmd', '/exec',
        '/upload', '/uploads', '/files',
        '/download', '/downloads',
        '/private', '/restricted', '/secure',
        '/dashboard', '/portal', '/console',
        '/graphql', '/graphiql',
        '/actuator', '/actuator/health',
        '/.env', '/.git', '/.svn',
        '/crossdomain.xml', '/clientaccesspolicy.xml',
    ]
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        
        base_domain = self._get_base_domain()
        
        for path in self.ADMIN_PATHS:
            url = f"{base_domain}{path}"
            response = self._make_request(url)
            
            if response is None:
                continue
            
            if response.status_code == 200:
                # Vérifier que ce n'est pas une page 404 personnalisée
                content_length = len(response.text)
                if content_length > 100:  # Probablement une vraie page
                    vulnerabilities.append({
                        'name': f'Page accessible: {path}',
                        'description': f'La page {path} est accessible et retourne 200.',
                        'severity': 'medium',
                        'affected_url': url,
                        'evidence': f'HTTP 200 - {content_length} bytes',
                        'remediation': f'Restreindre l\'accès à {path} par authentification.',
                        'reference_urls': [],
                        'check_name': 'admin_pages'
                    })
            
            elif response.status_code == 403:
                vulnerabilities.append({
                    'name': f'Accès refusé: {path}',
                    'description': f'La page {path} existe mais est protégée (403).',
                    'severity': 'info',
                    'affected_url': url,
                    'evidence': 'HTTP 403 Forbidden',
                    'remediation': f'Vérifier que {path} est correctement protégé.',
                    'reference_urls': [],
                    'check_name': 'admin_pages'
                })
            
            elif response.status_code == 302 or response.status_code == 301:
                location = response.headers.get('Location', '')
                vulnerabilities.append({
                    'name': f'Redirection: {path} → {location}',
                    'description': f'La page {path} redirige vers {location}.',
                    'severity': 'info',
                    'affected_url': url,
                    'evidence': f'HTTP {response.status_code} → {location}',
                    'remediation': 'Vérifier que la redirection est légitime.',
                    'reference_urls': [],
                    'check_name': 'admin_pages'
                })
        
        return vulnerabilities
