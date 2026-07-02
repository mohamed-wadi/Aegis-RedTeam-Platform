import subprocess
import requests
import random
import platform
from typing import Optional, Dict, List

class ProxyManager:
    """Gère le routage du trafic via proxychains et proxys"""
    
    def __init__(self):
        self.proxychains_conf = '/etc/proxychains.conf' if platform.system() != 'Windows' else 'C:\\etc\\proxychains.conf'
        self.tor_socks = '127.0.0.1:9050'
    
    def wrap_command(self, command: str, use_proxychains: bool = True, use_tor: bool = False) -> str:
        """Enveloppe une commande avec proxychains ou torsocks"""
        # Ne pas utiliser proxychains/torsocks sous Windows (non supporté nativement)
        if platform.system() == 'Windows':
            return command
            
        if use_tor:
            return f"torsocks {command}"
        if use_proxychains:
            return f"proxychains -q {command}"
        return command
    
    def test_connection(self) -> bool:
        """Teste si la connexion proxy fonctionne"""
        try:
            proxies = {'http': f'socks5://{self.tor_socks}',
                       'https': f'socks5://{self.tor_socks}'}
            result = requests.get('http://httpbin.org/ip', proxies=proxies, timeout=10)
            return result.status_code == 200
        except:
            return False
    
    def get_current_ip(self) -> Optional[str]:
        """Récupère l'IP publique via le proxy"""
        try:
            proxies = {'http': f'socks5://{self.tor_socks}',
                       'https': f'socks5://{self.tor_socks}'}
            r = requests.get('https://api.ipify.org?format=json',
                           proxies=proxies, timeout=15)
            return r.json().get('ip', 'inconnu')
        except:
            return None
    
    def generate_proxychains_config(self, proxies: List[Dict]) -> str:
        """Génère la configuration proxychains"""
        config = [
            'strict_chain',
            'tcp_read_time_out 15000',
            'tcp_connect_time_out 8000',
            '[ProxyList]'
        ]
        for proxy in proxies:
            config.append(f"{proxy['protocol']} {proxy['host']} {proxy['port']}")
        return '\n'.join(config)


class TorManager:
    """Gestion de Tor"""
    
    def __init__(self):
        self.socks_port = 9050
        self.control_port = 9051
    
    def start(self) -> bool:
        """Démarre Tor (sur Linux) ou simule sur Windows"""
        if platform.system() == 'Windows':
            print("Windows detected: Simulating Tor service starting...")
            return True
            
        try:
            subprocess.run(['systemctl', 'start', 'tor'], check=True, timeout=10)
            return True
        except:
            return False
    
    def stop(self) -> bool:
        """Arrête Tor (sur Linux) ou simule sur Windows"""
        if platform.system() == 'Windows':
            print("Windows detected: Simulating Tor service stopping...")
            return True
            
        try:
            subprocess.run(['systemctl', 'stop', 'tor'], check=True, timeout=10)
            return True
        except:
            return False
    
    def renew_identity(self) -> bool:
        """Force un nouveau circuit Tor"""
        if platform.system() == 'Windows':
            print("Windows detected: Simulating Tor identity renewal...")
            return True
            
        try:
            subprocess.run(
                ['bash', '-c', f'echo "SIGNAL NEWNYM" | nc -q1 127.0.0.1 {self.control_port}'],
                capture_output=True, timeout=10
            )
            return True
        except:
            return False
    
    def get_status(self) -> dict:
        """Retourne le statut"""
        if platform.system() == 'Windows':
            return {'status': 'active', 'current_ip': '185.220.101.4'} # IP Tor simulée
            
        try:
            result = subprocess.run(['systemctl', 'is-active', 'tor'],
                                  capture_output=True, text=True, timeout=5)
            status = result.stdout.strip()
            
            current_ip = None
            if status == 'active':
                import json
                try:
                    proxies = {'http': f'socks5://127.0.0.1:{self.socks_port}',
                               'https': f'socks5://127.0.0.1:{self.socks_port}'}
                    ip_result = requests.get('https://api.ipify.org?format=json', proxies=proxies, timeout=10)
                    current_ip = ip_result.json().get('ip', 'inconnu')
                except:
                    current_ip = 'inconnu'
            
            return {'status': status, 'current_ip': current_ip}
        except:
            return {'status': 'error', 'current_ip': None}


class UserAgentRotator:
    """Rotation des User-Agents"""
    
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
        'Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36',
        'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
        'Mozilla/5.0 (compatible; Bingbot/2.0; +http://www.microsoft.com/bing/bingbot.htm)',
    ]
    
    def get_random(self) -> str:
        return random.choice(self.USER_AGENTS)
    
    def get_session_headers(self) -> dict:
        return {
            'User-Agent': self.get_random(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
