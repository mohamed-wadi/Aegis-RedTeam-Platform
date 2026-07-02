from apps.audit.checks.base_check import BaseCheck
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

class DirectoryScanCheck(BaseCheck):
    """
    Scan de répertoires avec une wordlist intégrée.
    Utilise le threading pour accélérer le scan.
    """
    
    WORDLIST = [
        'admin', 'login', 'register', 'user', 'users', 'profile', 'account',
        'api', 'v1', 'v2', 'rest', 'graphql',
        'static', 'assets', 'css', 'js', 'img', 'images', 'fonts',
        'upload', 'uploads', 'files', 'download', 'downloads',
        'backup', 'backups', 'old', 'tmp', 'temp', 'test', 'tests',
        'config', 'configuration', 'conf', 'settings',
        'includes', 'include', 'inc', 'lib', 'libs', 'vendor',
        'src', 'source', 'app', 'application',
        'public', 'private', 'protected', 'secure', 'hidden',
        'panel', 'cpanel', 'dashboard',
        'phpmyadmin', 'pma', 'myadmin', 'adminer',
        'server-status', 'server-info',
        'logs', 'log', 'error_log', 'debug',
        'shell', 'cmd', 'exec', 'command',
        'ajax', 'async', 'callback', 'webhook',
        'cache', 'sessions', 'temp', 'tmp',
        'version', 'changelog', 'README', 'license',
        'robots.txt', 'sitemap.xml', 'crossdomain.xml',
        '.git', '.svn', '.hg', '.DS_Store',
        'wp-content', 'wp-includes', 'wp-admin',
        'index.php', 'index.html', 'index.htm',
        'default.aspx', 'web.config',
        '.env', '.env.example', '.env.production',
        'docker-compose.yml', 'Dockerfile',
        'package.json', 'composer.json', 'bower.json',
        'Gruntfile.js', 'gulpfile.js', 'webpack.config.js',
        'error', 'errors', '404', '500',
        'search', 'query', 'results',
        'contact', 'about', 'help', 'support',
        'terms', 'privacy', 'cookies',
        'sso', 'oauth', 'callback',
        'swagger', 'api-docs', 'documentation',
        'graphiql', 'playground',
    ]
    
    def run(self) -> List[Dict]:
        vulnerabilities = []
        base_domain = self._get_base_domain()
        
        def check_path(path: str) -> Dict:
            url = f"{base_domain}/{path}"
            try:
                response = self.session.get(url, timeout=10, verify=False)
                if response.status_code == 200 and len(response.text) > 50:
                    return {
                        'url': url,
                        'status': response.status_code,
                        'size': len(response.text)
                    }
            except:
                pass
            return None
        
        # Scanner seulement un échantillon de 40 chemins si on est en dev rapide pour éviter de ralentir Celery,
        # ou utiliser la liste complète. Choisissons la liste complète car on tourne avec 10 workers dans un pool.
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(check_path, path): path for path in self.WORDLIST}
            
            for future in as_completed(futures):
                result = future.result()
                if result:
                    vulnerabilities.append({
                        'name': f'Répertoire/fichier trouvé: {result["url"]}',
                        'description': f'Ressource accessible: {result["url"]} ({result["size"]} bytes).',
                        'severity': 'low',
                        'affected_url': result['url'],
                        'evidence': f'HTTP 200 - {result["size"]} bytes',
                        'remediation': 'Vérifier si cette ressource doit être publique.',
                        'reference_urls': [],
                        'check_name': 'directory_scan'
                    })
        
        return vulnerabilities
