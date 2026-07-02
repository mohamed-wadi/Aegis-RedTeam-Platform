from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import requests
from urllib.parse import urlparse

class BaseCheck(ABC):
    """
    Classe abstraite pour tous les checks de sécurité.
    Chaque check hérite et implémente run().
    """
    
    def __init__(self, target_url: str, target_ip: str, timeout: int = 30):
        self.target_url = target_url.rstrip('/')
        self.target_ip = target_ip
        self.timeout = timeout
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        self.session.timeout = timeout
        
        # Désactiver les avertissements SSL pour les certificats auto-signés
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        self.session.verify = False
    
    @abstractmethod
    def run(self) -> List[Dict]:
        pass
    
    def _make_request(self, url: str, method: str = 'GET', **kwargs) -> Optional[requests.Response]:
        try:
            # S'assurer que verify=False est passé pour outrepasser les erreurs SSL sur les cibles locales
            kwargs.setdefault('verify', False)
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
            return response
        except Exception:
            return None
    
    def _get_base_domain(self) -> str:
        parsed = urlparse(self.target_url)
        return f"{parsed.scheme}://{parsed.netloc}"
