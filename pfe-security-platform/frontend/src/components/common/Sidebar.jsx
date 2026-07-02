import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Target, Terminal, EyeOff, BellRing, FileSpreadsheet } from 'lucide-react';

const Sidebar = () => {
  const links = [
    { path: '/', label: 'Tableau de bord', icon: LayoutDashboard },
    { path: '/targets', label: 'Cibles d\'Audit', icon: Target },
    { path: '/exploitation', label: 'Terminal d\'Exploit', icon: Terminal },
    { path: '/stealth', label: 'Mode Furtif / Tor', icon: EyeOff },
    { path: '/wazuh', label: 'Alertes Wazuh', icon: BellRing },
    { path: '/reports', label: 'Rapports d\'Audit', icon: FileSpreadsheet },
  ];

  return (
    <aside style={{
      width: '260px',
      background: 'var(--bg-sidebar)',
      borderRight: '1px solid rgba(0, 212, 255, 0.15)',
      position: 'fixed',
      top: '60px',
      bottom: 0,
      left: 0,
      paddingTop: '20px',
      zIndex: 90,
      boxShadow: '2px 0 10px rgba(0,0,0,0.2)'
    }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '0 16px' }}>
        {links.map((link) => {
          const Icon = link.icon;
          return (
            <NavLink
              key={link.path}
              to={link.path}
              style={({ isActive }) => ({
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                borderRadius: '4px',
                fontFamily: 'var(--font-family-tech)',
                fontWeight: 600,
                fontSize: '1.05rem',
                textTransform: 'uppercase',
                letterSpacing: '0.5px',
                color: isActive ? 'var(--color-primary)' : 'var(--color-text-muted)',
                background: isActive ? 'rgba(0, 212, 255, 0.08)' : 'transparent',
                borderLeft: isActive ? '3px solid var(--color-primary)' : '3px solid transparent',
                transition: 'all 0.2s ease-in-out',
              })}
              onMouseEnter={(e) => {
                e.currentTarget.style.color = 'var(--color-primary)';
                e.currentTarget.style.background = 'rgba(0, 212, 255, 0.04)';
              }}
              onMouseLeave={(e) => {
                // Rétablir l'état d'origine si non actif
                const isActive = e.currentTarget.classList.contains('active');
                e.currentTarget.style.color = isActive ? 'var(--color-primary)' : 'var(--color-text-muted)';
                e.currentTarget.style.background = isActive ? 'rgba(0, 212, 255, 0.08)' : 'transparent';
              }}
            >
              <Icon size={18} />
              <span>{link.label}</span>
            </NavLink>
          );
        })}
      </div>
    </aside>
  );
};

export default Sidebar;
