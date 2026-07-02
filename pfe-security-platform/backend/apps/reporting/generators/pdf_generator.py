import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from django.utils import timezone
from apps.targets.models import Target
from apps.discovery.models import DiscoveryResult
from apps.audit.models import Audit, Vulnerability
from apps.exploitation.models import ExploitationSession
from apps.red_team.advisor import RedTeamAdvisor, AttackContext

class PDFReportGenerator:
    """Générateur de rapport d'audit de sécurité au format PDF professionnel (format livre)"""
    
    def __init__(self, target: Target, output_path: str):
        self.target = target
        self.output_path = output_path
        self.doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=40,
            bottomMargin=40
        )
        self.styles = getSampleStyleSheet()
        self._setup_styles()
        
    def _setup_styles(self):
        # Couleurs personnalisées
        self.primary_color = colors.HexColor("#1b2a4a")   # Bleu foncé executive
        self.secondary_color = colors.HexColor("#00d4ff") # Cyan accents
        self.text_color = colors.HexColor("#2d3748")      # Gris foncé
        self.light_bg = colors.HexColor("#f7fafc")        # Gris clair
        
        # Styles de paragraphes personnalisés
        self.styles.add(ParagraphStyle(
            name='CoverTitle',
            fontName='Helvetica-Bold',
            fontSize=28,
            leading=34,
            textColor=self.primary_color,
            alignment=1, # Centré
            spaceAfter=15
        ))
        
        self.styles.add(ParagraphStyle(
            name='CoverSubtitle',
            fontName='Helvetica',
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#718096"),
            alignment=1,
            spaceAfter=50
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            fontName='Helvetica-Bold',
            fontSize=18,
            leading=22,
            textColor=self.primary_color,
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubsectionHeading',
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#2d3748"),
            spaceBefore=10,
            spaceAfter=6,
            keepWithNext=True
        ))
        
        self.styles.add(ParagraphStyle(
            name='ReportBody',
            fontName='Helvetica',
            fontSize=10.5,
            leading=14,
            textColor=self.text_color,
            spaceAfter=8
        ))
        
        self.styles.add(ParagraphStyle(
            name='TableHeader',
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=12,
            textColor=colors.white
        ))
        
        self.styles.add(ParagraphStyle(
            name='TableCell',
            fontName='Helvetica',
            fontSize=9.5,
            leading=12,
            textColor=self.text_color
        ))
        
        # Style pour la sévérité des vulnérabilités
        self.severity_colors = {
            'critical': colors.HexColor("#e53e3e"), # Rouge
            'high': colors.HexColor("#dd6b20"),     # Orange
            'medium': colors.HexColor("#d69e2e"),   # Jaune
            'low': colors.HexColor("#38a169"),      # Vert
            'info': colors.HexColor("#3182ce")       # Bleu
        }
        
    def generate(self):
        """Génère et écrit le document PDF final"""
        story = []
        
        # --- 1. Page de garde ---
        story.append(Spacer(1, 100))
        story.append(Paragraph("PLATEFORME D'AUDIT DE SÉCURITÉ PFE", self.styles['CoverSubtitle']))
        story.append(Paragraph("RAPPORT D'AUDIT DE SÉCURITÉ TECHNIQUE", self.styles['CoverTitle']))
        story.append(Spacer(1, 10))
        
        # Ligne de séparation décorative
        sep_table = Table([[""]], colWidths=[530], rowHeights=[4])
        sep_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), self.primary_color),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(sep_table)
        story.append(Spacer(1, 40))
        
        # Métadonnées de garde
        meta_data = [
            [Paragraph("<b>Cible :</b>", self.styles['TableCell']), Paragraph(self.target.name, self.styles['TableCell'])],
            [Paragraph("<b>URL :</b>", self.styles['TableCell']), Paragraph(self.target.url, self.styles['TableCell'])],
            [Paragraph("<b>Adresse IP :</b>", self.styles['TableCell']), Paragraph(self.target.ip_address or 'Résolution échouée', self.styles['TableCell'])],
            [Paragraph("<b>Date de génération :</b>", self.styles['TableCell']), Paragraph(timezone.now().strftime("%d %B %Y à %H:%M"), self.styles['TableCell'])],
            [Paragraph("<b>Statut :</b>", self.styles['TableCell']), Paragraph("CONFIDENTIEL", self.styles['TableCell'])],
        ]
        meta_table = Table(meta_data, colWidths=[150, 380])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), self.light_bg),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#e2e8f0")),
            ('PADDING', (0,0), (-1,-1), 10),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(meta_table)
        
        story.append(PageBreak())
        
        # --- 2. Synthèse Executive ---
        story.append(Paragraph("1. Synthèse Executive", self.styles['SectionHeading']))
        story.append(Paragraph(
            "Ce rapport présente les résultats de l'audit de sécurité automatisé et manuel réalisé sur l'application cible. "
            "L'objectif de cet audit est d'évaluer la posture globale de sécurité de la cible, d'identifier les vulnérabilités exploitables "
            "et de proposer des recommandations de correction appropriées.",
            self.styles['ReportBody']
        ))
        
        # Récupérer les vulnérabilités de la cible
        last_audit = self.target.get_last_audit()
        vulns = last_audit.vulnerabilities.all() if last_audit else []
        
        total_vulns = len(vulns)
        critical_count = sum(1 for v in vulns if v.severity == 'critical')
        high_count = sum(1 for v in vulns if v.severity == 'high')
        medium_count = sum(1 for v in vulns if v.severity == 'medium')
        low_count = sum(1 for v in vulns if v.severity == 'low')
        info_count = sum(1 for v in vulns if v.severity == 'info')
        
        score = last_audit.security_score if last_audit else 100
        
        story.append(Paragraph(
            f"L'audit automatisé a détecté un total de <b>{total_vulns} vulnérabilités</b>. "
            f"Le score de sécurité global est estimé à <b>{score}/100</b>, traduisant un niveau de risque <b>{self._get_risk_label(last_audit)}</b>.",
            self.styles['ReportBody']
        ))
        
        # Tableau récapitulatif des vulnérabilités
        summary_data = [
            [Paragraph("<b>Sévérité</b>", self.styles['TableHeader']), Paragraph("<b>Nombre</b>", self.styles['TableHeader'])],
            [Paragraph("<font color='#e53e3e'><b>Critique</b></font>", self.styles['TableCell']), Paragraph(str(critical_count), self.styles['TableCell'])],
            [Paragraph("<font color='#dd6b20'><b>Élevée</b></font>", self.styles['TableCell']), Paragraph(str(high_count), self.styles['TableCell'])],
            [Paragraph("<font color='#d69e2e'><b>Moyenne</b></font>", self.styles['TableCell']), Paragraph(str(medium_count), self.styles['TableCell'])],
            [Paragraph("<font color='#38a169'><b>Faible</b></font>", self.styles['TableCell']), Paragraph(str(low_count), self.styles['TableCell'])],
            [Paragraph("<font color='#3182ce'><b>Information</b></font>", self.styles['TableCell']), Paragraph(str(info_count), self.styles['TableCell'])],
        ]
        summary_table = Table(summary_data, colWidths=[260, 260])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), self.primary_color),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, self.light_bg]),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # --- 3. Découverte de ports et technologies ---
        story.append(Paragraph("2. Découverte Réseau et Applicative", self.styles['SectionHeading']))
        last_disc = self.target.get_last_discovery()
        
        if last_disc:
            story.append(Paragraph("<b>2.1 Ports Ouverts</b>", self.styles['SubsectionHeading']))
            ports = last_disc.ports.filter(state='open')
            if ports:
                ports_data = [
                    [
                        Paragraph("<b>Port</b>", self.styles['TableHeader']),
                        Paragraph("<b>Service</b>", self.styles['TableHeader']),
                        Paragraph("<b>Version</b>", self.styles['TableHeader']),
                        Paragraph("<b>Produit</b>", self.styles['TableHeader'])
                    ]
                ]
                for p in ports:
                    ports_data.append([
                        Paragraph(f"{p.port_number}/{p.protocol.upper()}", self.styles['TableCell']),
                        Paragraph(p.service_name or 'Inconnu', self.styles['TableCell']),
                        Paragraph(p.service_version or '-', self.styles['TableCell']),
                        Paragraph(p.service_product or '-', self.styles['TableCell']),
                    ])
                ports_table = Table(ports_data, colWidths=[100, 120, 150, 160])
                ports_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), self.primary_color),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
                    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, self.light_bg]),
                    ('PADDING', (0,0), (-1,-1), 6),
                ]))
                story.append(ports_table)
            else:
                story.append(Paragraph("Aucun port ouvert n'a été détecté.", self.styles['ReportBody']))
                
            story.append(Spacer(1, 15))
            
            story.append(Paragraph("<b>2.2 Technologies Détectées</b>", self.styles['SubsectionHeading']))
            techs = last_disc.technologies.all()
            if techs:
                techs_data = [
                    [
                        Paragraph("<b>Nom</b>", self.styles['TableHeader']),
                        Paragraph("<b>Catégorie</b>", self.styles['TableHeader']),
                        Paragraph("<b>Version</b>", self.styles['TableHeader'])
                    ]
                ]
                for t in techs:
                    techs_data.append([
                        Paragraph(t.name, self.styles['TableCell']),
                        Paragraph(t.get_category_display() or 'Autre', self.styles['TableCell']),
                        Paragraph(t.version or '-', self.styles['TableCell']),
                    ])
                techs_table = Table(techs_data, colWidths=[180, 180, 170])
                techs_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), self.primary_color),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
                    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, self.light_bg]),
                    ('PADDING', (0,0), (-1,-1), 6),
                ]))
                story.append(techs_table)
            else:
                story.append(Paragraph("Aucune technologie web n'a pu être identifiée.", self.styles['ReportBody']))
        else:
            story.append(Paragraph("Aucune donnée de découverte disponible pour cette cible.", self.styles['ReportBody']))
            
        story.append(PageBreak())
        
        # --- 4. Vulnérabilités Détaillées ---
        story.append(Paragraph("3. Vulnérabilités Identifiées", self.styles['SectionHeading']))
        if vulns:
            for idx, v in enumerate(vulns, start=1):
                # Bloc KeepTogether pour éviter de couper une vulnérabilité entre deux pages
                vuln_elements = []
                sev_label = f"[{v.severity.upper()}]"
                vuln_elements.append(Paragraph(f"<b>3.{idx} {v.name}</b>", self.styles['SubsectionHeading']))
                
                # Tableau de détails de la vulnérabilité
                sev_color = self.severity_colors.get(v.severity, colors.black)
                vuln_meta = [
                    [Paragraph("<b>Sévérité :</b>", self.styles['TableCell']), Paragraph(f"<font color='{sev_color}'><b>{v.get_severity_display()}</b></font>", self.styles['TableCell'])],
                    [Paragraph("<b>URL Affectée :</b>", self.styles['TableCell']), Paragraph(v.affected_url or self.target.url, self.styles['TableCell'])],
                    [Paragraph("<b>Paramètre :</b>", self.styles['TableCell']), Paragraph(v.affected_parameter or '-', self.styles['TableCell'])],
                    [Paragraph("<b>Module de test :</b>", self.styles['TableCell']), Paragraph(v.check_name, self.styles['TableCell'])],
                ]
                meta_tbl = Table(vuln_meta, colWidths=[120, 410])
                meta_tbl.setStyle(TableStyle([
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
                    ('BACKGROUND', (0,0), (0,-1), self.light_bg),
                    ('PADDING', (0,0), (-1,-1), 5),
                ]))
                vuln_elements.append(meta_tbl)
                vuln_elements.append(Spacer(1, 8))
                
                vuln_elements.append(Paragraph("<b>Description :</b>", self.styles['TableCell']))
                vuln_elements.append(Paragraph(v.description, self.styles['ReportBody']))
                
                if v.evidence:
                    vuln_elements.append(Paragraph("<b>Preuve (Evidence) :</b>", self.styles['TableCell']))
                    # Afficher les logs/preuvages dans un encadré gris
                    ev_tbl = Table([[Paragraph(f"<font face='Courier' size='8'>{v.evidence.replace('<', '&lt;').replace('>', '&gt;')}</font>", self.styles['TableCell'])]], colWidths=[530])
                    ev_tbl.setStyle(TableStyle([
                        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#1a202c")), # Fond console
                        ('TEXTCOLOR', (0,0), (-1,-1), colors.white),
                        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#718096")),
                        ('PADDING', (0,0), (-1,-1), 8),
                    ]))
                    vuln_elements.append(ev_tbl)
                    vuln_elements.append(Spacer(1, 8))
                    
                vuln_elements.append(Paragraph("<b>Recommandation de Correction :</b>", self.styles['TableCell']))
                vuln_elements.append(Paragraph(v.remediation, self.styles['ReportBody']))
                
                vuln_elements.append(Spacer(1, 15))
                story.append(KeepTogether(vuln_elements))
        else:
            story.append(Paragraph("Aucune vulnérabilité n'a été détectée lors de l'audit automatisé.", self.styles['ReportBody']))
            
        story.append(PageBreak())
        
        # --- 5. Historique d'exploitation et Red Team Advisor ---
        story.append(Paragraph("4. Exploitation et Kill Chain Advisor", self.styles['SectionHeading']))
        
        # 4.1 Sessions d'exploitation
        story.append(Paragraph("<b>4.1 Historique des Sessions d'Exploitation</b>", self.styles['SubsectionHeading']))
        sessions = self.target.exploitation_sessions.all()
        if sessions:
            for s in sessions[:3]: # Limiter aux 3 dernières sessions
                story.append(Paragraph(
                    f"Session #{s.id} démarrée le {s.started_at.strftime('%d/%m/%Y %H:%M')} par {s.user.username}. "
                    f"Statut : {s.get_status_display()}.",
                    self.styles['ReportBody']
                ))
                commands = s.commands.all()
                if commands:
                    cmd_lines = []
                    for c in commands[:10]: # Limiter à 10 commandes
                        cmd_lines.append(f"$ {c.command}\n[Exit: {c.exit_code or 0}] {c.output[:150]}...")
                    cmd_box = Table([[Paragraph(f"<font face='Courier' size='8'>{'<br/>'.join(cmd_lines).replace('<', '&lt;').replace('>', '&gt;')}</font>", self.styles['TableCell'])]], colWidths=[530])
                    cmd_box.setStyle(TableStyle([
                        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#1a202c")),
                        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#718096")),
                        ('PADDING', (0,0), (-1,-1), 8),
                    ]))
                    story.append(cmd_box)
                    story.append(Spacer(1, 10))
        else:
            story.append(Paragraph("Aucune session d'exploitation manuelle n'a été enregistrée pour cette cible.", self.styles['ReportBody']))
            
        story.append(Spacer(1, 15))
        
        # 4.2 Prochaines étapes de Kill Chain (Advisor)
        story.append(Paragraph("<b>4.2 Analyse d'Advising de la Kill Chain</b>", self.styles['SubsectionHeading']))
        story.append(Paragraph(
            "Le moteur Red Team Advisor a corrélé les ports ouverts et les vulnérabilités identifiées "
            "afin de proposer le chemin d'exploitation (kill chain) optimal.",
            self.styles['ReportBody']
        ))
        
        # Générer des recommandations à la volée pour le rapport
        adv_context = AttackContext(
            target_name=self.target.name,
            target_url=self.target.url,
            target_ip=self.target.ip_address or '127.0.0.1',
            open_ports=list(last_disc.ports.filter(state='open').values_list('port_number', flat=True)) if last_disc else [],
            technologies=list(last_disc.technologies.values_list('name', flat=True)) if last_disc else [],
            vulnerabilities_found=[{'name': v.name, 'severity': v.severity, 'check_name': v.check_name} for v in vulns],
            exploited_vulnerabilities=[],
            extracted_data=[],
            current_access_level='none',
            last_commands=[],
            session_duration=0,
            user_experience='intermediate'
        )
        advisor = RedTeamAdvisor()
        recs = advisor.analyze(adv_context)
        
        if recs:
            recs_data = [
                [
                    Paragraph("<b>Priorité</b>", self.styles['TableHeader']),
                    Paragraph("<b>Action suggérée</b>", self.styles['TableHeader']),
                    Paragraph("<b>Technique MITRE</b>", self.styles['TableHeader']),
                    Paragraph("<b>Difficulté / Risque</b>", self.styles['TableHeader'])
                ]
            ]
            for idx, r in enumerate(recs[:5], start=1):
                recs_data.append([
                    Paragraph(str(idx), self.styles['TableCell']),
                    Paragraph(f"<b>{r['title']}</b><br/>{r['description']}", self.styles['TableCell']),
                    Paragraph(f"{r['mitre_technique_id']} ({r['mitre_technique_name']})", self.styles['TableCell']),
                    Paragraph(f"{r['difficulty'].upper()} / {r['risk'].upper()}", self.styles['TableCell']),
                ])
            recs_table = Table(recs_data, colWidths=[60, 200, 160, 110])
            recs_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), self.primary_color),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, self.light_bg]),
                ('PADDING', (0,0), (-1,-1), 6),
            ]))
            story.append(recs_table)
        else:
            story.append(Paragraph("Aucune suggestion d'action n'a pu être formulée.", self.styles['ReportBody']))
            
        story.append(Spacer(1, 30))
        
        # --- 6. Conclusion et signatures ---
        story.append(Paragraph("5. Conclusion et Signature", self.styles['SectionHeading']))
        story.append(Paragraph(
            "La sécurisation des éléments signalés dans ce rapport doit être traitée en priorité absolue, en particulier "
            "les vulnérabilités de sévérité Critique et Élevée. La mise en place de corrections d'en-têtes HTTP et de configurations de cookies "
            "constitue un premier rempart simple et efficace contre de nombreuses attaques courantes.",
            self.styles['ReportBody']
        ))
        story.append(Spacer(1, 50))
        
        # Bloc de signature
        sig_data = [
            [Paragraph("<b>Généré automatiquement par :</b>", self.styles['TableCell']), Paragraph("<b>Validé par l'auditeur :</b>", self.styles['TableCell'])],
            [Paragraph("Plateforme de sécurité PFE", self.styles['TableCell']), Paragraph("Signature et date :", self.styles['TableCell'])],
        ]
        sig_tbl = Table(sig_data, colWidths=[260, 260])
        sig_tbl.setStyle(TableStyle([
            ('LINEBELOW', (0,1), (-1,1), 1, colors.HexColor("#718096")),
            ('PADDING', (0,0), (-1,-1), 10),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(sig_tbl)
        
        # Lancer la génération
        self.doc.build(story)

    def _get_risk_label(self, audit: Optional[Audit]) -> str:
        if not audit or not audit.risk_level:
            return "FAIBLE"
        risk_labels = {
            'critical': "CRITIQUE",
            'high': "ÉLEVÉ",
            'medium': "MOYEN",
            'low': "FAIBLE",
            'info': "NÉGLIGEABLE"
        }
        return risk_labels.get(audit.risk_level, "FAIBLE")
