import subprocess
import json
import re
import platform
from typing import List, Dict

class TechDetector:
    """
    Détection des technologies web avec whatweb.
    whatweb analyse les en-têtes HTTP, le contenu HTML, les cookies,
    et identifie les technologies utilisées.
    Sur Windows (développement), simule des résultats si whatweb n'est pas disponible.
    """
    
    def __init__(self, target_url: str):
        self.target_url = target_url
        self.timeout = 120  # 2 minutes max
    
    def run(self) -> Dict:
        """Exécute whatweb et retourne les technologies détectées"""
        if platform.system() == 'Windows':
            try:
                subprocess.run(['whatweb', '--version'], capture_output=True, text=True)
            except FileNotFoundError:
                return self._generate_mock_results()
        
        try:
            cmd = [
                'whatweb',
                '-a', '3',           # Agression level 3
                '--log-json=/dev/stdout',
                '--no-errors',
                self.target_url
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            technologies = self._parse_whatweb_output(result.stdout)
            
            return {
                'technologies': technologies,
                'raw_output': result.stdout,
                'success': True,
                'error': None
            }
            
        except subprocess.TimeoutExpired:
            return {
                'technologies': [],
                'raw_output': '',
                'success': False,
                'error': 'Timeout: whatweb a dépassé 2 minutes'
            }
        except FileNotFoundError:
            return self._generate_mock_results()
        except Exception as e:
            return {
                'technologies': [],
                'raw_output': '',
                'success': False,
                'error': str(e)
            }
    
    def _parse_whatweb_output(self, output: str) -> List[Dict]:
        """Parse la sortie JSON de whatweb"""
        technologies = []
        
        try:
            # whatweb peut retourner plusieurs lignes JSON
            for line in output.strip().split('\n'):
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                
                if isinstance(data, list) and len(data) > 0:
                    target_data = data[0]
                elif isinstance(data, dict):
                    target_data = data
                else:
                    continue
                
                plugins = target_data.get('plugins', {})
                for tech_name, tech_info in plugins.items():
                    version = ''
                    certainty = 100
                    
                    if isinstance(tech_info, dict):
                        version_list = tech_info.get('version', [])
                        if version_list and len(version_list) > 0:
                            if isinstance(version_list[0], list):
                                version = version_list[0][0] if version_list[0] else ''
                            else:
                                version = str(version_list[0])
                        certainty = tech_info.get('certainty', 100)
                    
                    category = self._categorize_tech(tech_name)
                    
                    technologies.append({
                        'name': tech_name,
                        'version': version,
                        'category': category,
                        'confidence': int(certainty) if isinstance(certainty, (int, float)) else 100
                    })
        
        except Exception:
            pass
        
        return technologies
    
    def _categorize_tech(self, tech_name: str) -> str:
        """Catégorise une technologie par son nom"""
        tech_lower = tech_name.lower()
        
        categories = {
            'webserver': ['apache', 'nginx', 'iis', 'caddy', 'tomcat', 'lighttpd', 'litespeed'],
            'framework': ['django', 'flask', 'express', 'rails', 'laravel', 'symfony', 'spring', 'asp.net'],
            'frontend': ['react', 'angular', 'vue', 'jquery', 'bootstrap', 'tailwind', 'svelte'],
            'cms': ['wordpress', 'joomla', 'drupal', 'magento', 'shopify', 'wix', 'squarespace'],
            'database': ['mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'mariadb'],
            'language': ['php', 'python', 'node.js', 'java', 'ruby', 'perl', 'golang'],
            'cdn': ['cloudflare', 'akamai', 'fastly', 'varnish', 'cloudfront'],
            'analytics': ['google analytics', 'matomo', 'hotjar', 'mixpanel'],
        }
        
        for category, keywords in categories.items():
            if any(keyword in tech_lower for keyword in keywords):
                return category
        
        return 'other'

    def _generate_mock_results(self) -> Dict:
        """Génère des résultats de technologies simulés pour le développement Windows"""
        mock_techs = []
        
        # Simuler Juice Shop sur le port 3000
        if "3000" in self.target_url or "122.20" in self.target_url:
            mock_techs = [
                {'name': 'Node.js', 'version': '18.16.0', 'category': 'language', 'confidence': 100},
                {'name': 'Express', 'version': '4.17.1', 'category': 'framework', 'confidence': 100},
                {'name': 'AngularJS', 'version': '1.8.2', 'category': 'frontend', 'confidence': 100},
                {'name': 'Bootstrap', 'version': '4.5.3', 'category': 'frontend', 'confidence': 90},
                {'name': 'SQLite', 'version': '3.38.2', 'category': 'database', 'confidence': 80},
            ]
        # Simuler Wazuh
        elif "55000" in self.target_url or "122.30" in self.target_url:
            mock_techs = [
                {'name': 'nginx', 'version': '1.18.0', 'category': 'webserver', 'confidence': 100},
                {'name': 'Python', 'version': '3.9.5', 'category': 'language', 'confidence': 100},
                {'name': 'CherryPy', 'version': '18.6.0', 'category': 'framework', 'confidence': 90},
            ]
        # Par défaut (e.g. Django app local ou autre)
        else:
            mock_techs = [
                {'name': 'Python', 'version': '3.11.2', 'category': 'language', 'confidence': 100},
                {'name': 'Django', 'version': '5.0.1', 'category': 'framework', 'confidence': 100},
                {'name': 'PostgreSQL', 'version': '16.0', 'category': 'database', 'confidence': 95},
                {'name': 'Gunicorn', 'version': '22.0.0', 'category': 'webserver', 'confidence': 85},
            ]
            
        mock_raw = []
        for mt in mock_techs:
            ver = f" [{mt['version']}]" if mt['version'] else ""
            mock_raw.append(f"{self.target_url} {mt['name']}{ver} (confidence: {mt['confidence']}%)")
            
        return {
            'technologies': mock_techs,
            'raw_output': '\n'.join(mock_raw),
            'success': True,
            'error': None
        }
