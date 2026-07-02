from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class AttackContext:
    target_name: str
    target_url: str
    target_ip: str
    open_ports: List[int]
    technologies: List[str]
    vulnerabilities_found: List[Dict]
    exploited_vulnerabilities: List[str]
    extracted_data: List[str]
    current_access_level: str  # none, low, user, admin, root
    last_commands: List[str]
    session_duration: int
    user_experience: str  # beginner, intermediate, advanced, expert


class RecommendedAction:
    def __init__(self, priority: int, title: str, description: str, command: str,
                 category: str, mitre_technique_id: str, mitre_technique_name: str,
                 difficulty: str, risk: str, reasoning: str, expected_outcome: str):
        self.priority = priority
        self.title = title
        self.description = description
        self.command = command
        self.category = category  # recon, exploit, escalade, persistence, pivot, exfil, stealth
        self.mitre_technique_id = mitre_technique_id
        self.mitre_technique_name = mitre_technique_name
        self.difficulty = difficulty
        self.risk = risk
        self.reasoning = reasoning
        self.expected_outcome = expected_outcome
        
    def to_dict(self):
        return {
            'priority': self.priority,
            'title': self.title,
            'description': self.description,
            'command': self.command,
            'category': self.category,
            'mitre_technique_id': self.mitre_technique_id,
            'mitre_technique_name': self.mitre_technique_name,
            'difficulty': self.difficulty,
            'risk': self.risk,
            'reasoning': self.reasoning,
            'expected_outcome': self.expected_outcome
        }


class RedTeamAdvisor:
    """
    Conseille la prochaine action optimale.
    Analyse le contexte de l'attaque et propose les 10 meilleures actions.
    """
    
    def analyze(self, context: AttackContext) -> List[Dict]:
        recommendations = []
        
        # 1. Vulnérabilités non exploitées
        recommendations.extend(self._check_unexploited_vulns(context))
        
        # 2. Escalade de privilèges
        recommendations.extend(self._check_escalation(context))
        
        # 3. Extraction de données
        recommendations.extend(self._check_data_extraction(context))
        
        # 4. Pivoting vers d'autres machines
        recommendations.extend(self._check_pivot(context))
        
        # 5. Persistance
        recommendations.extend(self._check_persistence(context))
        
        # 6. Furtivité
        recommendations.extend(self._check_stealth(context))
        
        # Trier par priorité
        recommendations.sort(key=lambda r: r.priority)
        
        return [r.to_dict() for r in recommendations[:10]]
    
    def _check_unexploited_vulns(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        for vuln in context.vulnerabilities_found:
            vuln_type = vuln.get('check_name', '')
            if vuln_type not in context.exploited_vulnerabilities:
                actions.append(RecommendedAction(
                    priority=1,
                    title=f"Exploiter: {vuln.get('name', 'Vulnérabilité')}",
                    description=f"La vulnérabilité '{vuln.get('name')}' a été détectée sur la cible mais n'a pas encore été exploitée.",
                    command=f"curl -s '{context.target_url}'", # Valeur par défaut
                    category='exploit',
                    mitre_technique_id='T1190',
                    mitre_technique_name='Exploit Public-Facing Application',
                    difficulty='medium',
                    risk='medium',
                    reasoning=f"Vulnérabilité '{vuln.get('name')}' confirmée par l'audit automatisé.",
                    expected_outcome="Accès initial ou exécution de code sur le serveur"
                ))
        return actions
    
    def _check_escalation(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        if context.current_access_level in ['none', 'low', 'user']:
            actions.append(RecommendedAction(
                priority=2,
                title="Énumération locale pour escalade de privilèges",
                description="Rechercher des binaires SUID mal configurés, des droits sudo abusifs ou des tâches cron éditables.",
                command="find / -perm -4000 2>/dev/null; getcap -r / 2>/dev/null; cat /etc/crontab 2>/dev/null",
                category='escalade',
                mitre_technique_id='T1068',
                mitre_technique_name='Exploitation for Privilege Escalation',
                difficulty='easy',
                risk='low',
                reasoning=f"Accès actuel : '{context.current_access_level}'. L'escalade vers admin/root est requise pour compromettre entièrement la machine.",
                expected_outcome="Liste des vecteurs d'escalade potentiels"
            ))
        return actions
    
    def _check_data_extraction(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        if context.current_access_level in ['admin', 'root'] and not context.extracted_data:
            actions.append(RecommendedAction(
                priority=3,
                title="Recherche et extraction de fichiers sensibles",
                description="Rechercher les fichiers de configuration, les fichiers d'environnement (.env) et les clés de chiffrement.",
                command="find / -name '*.env' -o -name 'config*.php' -o -name '*.db' 2>/dev/null; cat /etc/shadow 2>/dev/null",
                category='exfil',
                mitre_technique_id='T1567',
                mitre_technique_name='Exfiltration Over Web Service',
                difficulty='easy',
                risk='medium',
                reasoning="Droits d'administration obtenus. L'étape suivante logique est de collecter les données d'impact ou de pillage.",
                expected_outcome="Credentials et informations d'authentification pour d'autres services"
            ))
        return actions
    
    def _check_pivot(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        if context.current_access_level in ['admin', 'root']:
            actions.append(RecommendedAction(
                priority=4,
                title="Scan de découverte réseau interne",
                description="Scanner le sous-réseau interne pour identifier de nouvelles machines à compromettre.",
                command="for i in $(seq 1 254); do ping -c 1 -W 1 192.168.122.$i >/dev/null && echo \"Host Up: 192.168.122.$i\"; done",
                category='pivot',
                mitre_technique_id='T1018',
                mitre_technique_name='Remote System Discovery',
                difficulty='medium',
                risk='medium',
                reasoning="Accès root obtenu sur la cible. On peut désormais l'utiliser comme rebond vers le reste de l'infrastructure.",
                expected_outcome="Liste des IP actives dans le réseau interne de la cible"
            ))
        return actions
    
    def _check_persistence(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        if context.current_access_level in ['admin', 'root']:
            actions.append(RecommendedAction(
                priority=5,
                title="Établir une persistance via clé SSH",
                description="Injecter notre clé publique SSH dans le dossier de l'utilisateur root.",
                command="mkdir -p ~/.ssh && echo 'ssh-rsa AAAAB3...' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys",
                category='persistence',
                mitre_technique_id='T1098',
                mitre_technique_name='Account Manipulation',
                difficulty='easy',
                risk='high',
                reasoning="Afin de conserver notre accès même après correction de la vulnérabilité ou redémarrage.",
                expected_outcome="Accès persistant par SSH direct"
            ))
        return actions
    
    def _check_stealth(self, context: AttackContext) -> List[RecommendedAction]:
        actions = []
        actions.append(RecommendedAction(
            priority=6,
            title="Activer Tor / Proxychains pour anonymiser le scan",
            description="Router le trafic réseau via le réseau Tor pour masquer l'adresse IP d'origine de l'attaquant.",
            command="systemctl start tor; proxychains -q curl https://check.torproject.org/api/ip",
            category='stealth',
            mitre_technique_id='T1090',
            mitre_technique_name='Proxy',
            difficulty='medium',
            risk='low',
            reasoning="Réduire le risque de détection ou de blocage de l'adresse IP de contrôle par les pare-feux.",
            expected_outcome="Trafic entièrement chiffré et routé par Tor"
        ))
        return actions
