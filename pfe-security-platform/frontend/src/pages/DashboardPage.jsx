import React, { useEffect, useState } from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, LineChart, Line, CartesianGrid, Legend } from 'recharts';
import { Shield, Target, Terminal, AlertTriangle, Play, CheckCircle } from 'lucide-react';
import api from '../services/api';

const DashboardPage = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await api.get('/dashboard/stats/');
        setData(res.data);
      } catch (err) {
        console.error("Failed to load dashboard stats", err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80vh', color: 'var(--color-primary)' }}>
        <h3>CHARGEMENT DE L'ENVIRONNEMENT...</h3>
      </div>
    );
  }

  const counters = data?.counters || { targets: 0, audits: 0, active_sessions: 0, total_vulnerabilities: 0 };
  const severities = data?.severities || { critical: 0, high: 0, medium: 0, low: 0, info: 0 };
  const recentActivity = data?.recent_activity || [];
  const history = data?.history || [];

  // Transformer les sévérités pour Recharts
  const severityChartData = [
    { name: 'Critique', count: severities.critical, fill: '#ff4757' },
    { name: 'Élevé', count: severities.high, fill: '#ff6348' },
    { name: 'Moyen', count: severities.medium, fill: '#ffa502' },
    { name: 'Faible', count: severities.low, fill: '#2ed573' },
    { name: 'Info', count: severities.info, fill: '#1e90ff' }
  ];

  return (
    <div>
      <div style={{ marginBottom: '35px' }}>
        <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', textShadow: '0 0 8px rgba(0, 212, 255, 0.4)' }}>
          Tableau de bord
        </h1>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '1rem', marginTop: '5px' }}>
          Vue d'ensemble de la posture de sécurité et de l'activité de l'infrastructure
        </p>
      </div>

      {/* Cartes de compteurs de statistiques */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
        gap: '24px',
        marginBottom: '40px'
      }}>
        <div className="cyber-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ color: 'var(--color-text-muted)', textTransform: 'uppercase', fontSize: '0.85rem' }}>Cibles d'Audit</p>
              <h3 style={{ fontSize: '2.5rem', marginTop: '10px', color: '#fff' }}>{counters.targets}</h3>
            </div>
            <Target size={36} color="var(--color-primary)" />
          </div>
        </div>

        <div className="cyber-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ color: 'var(--color-text-muted)', textTransform: 'uppercase', fontSize: '0.85rem' }}>Audits Réalisés</p>
              <h3 style={{ fontSize: '2.5rem', marginTop: '10px', color: '#fff' }}>{counters.audits}</h3>
            </div>
            <Shield size={36} color="var(--color-success)" />
          </div>
        </div>

        <div className="cyber-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ color: 'var(--color-text-muted)', textTransform: 'uppercase', fontSize: '0.85rem' }}>Terminaux Actifs</p>
              <h3 style={{ fontSize: '2.5rem', marginTop: '10px', color: '#fff' }}>{counters.active_sessions}</h3>
            </div>
            <Terminal size={36} color="var(--color-accent)" />
          </div>
        </div>

        <div className="cyber-card danger">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ color: 'var(--color-text-muted)', textTransform: 'uppercase', fontSize: '0.85rem' }}>Vulnérabilités</p>
              <h3 style={{ fontSize: '2.5rem', marginTop: '10px', color: 'var(--color-danger)' }}>{counters.total_vulnerabilities}</h3>
            </div>
            <AlertTriangle size={36} color="var(--color-danger)" style={{ filter: 'drop-shadow(0 0 4px var(--color-danger))' }} />
          </div>
        </div>
      </div>

      {/* Graphiques */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(450px, 1fr))',
        gap: '24px',
        marginBottom: '40px'
      }}>
        <div className="cyber-card">
          <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Distribution des Filles de Risque</h3>
          <div style={{ height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={severityChartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <XAxis dataKey="name" stroke="var(--color-text-muted)" />
                <YAxis stroke="var(--color-text-muted)" />
                <Tooltip 
                  contentStyle={{ backgroundColor: 'var(--bg-card)', borderColor: 'rgba(0, 212, 255, 0.2)', color: '#fff' }}
                  cursor={{ fill: 'rgba(0, 212, 255, 0.05)' }}
                />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {severityChartData.map((entry, index) => (
                    <Bar key={`cell-${index}`} dataKey="count" fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="cyber-card">
          <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Historique des Audits & Menaces</h3>
          <div style={{ height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={history} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="date" stroke="var(--color-text-muted)" />
                <YAxis stroke="var(--color-text-muted)" />
                <Tooltip contentStyle={{ backgroundColor: 'var(--bg-card)', borderColor: 'rgba(0, 212, 255, 0.2)', color: '#fff' }} />
                <Legend textStyle={{ color: 'var(--color-text-main)' }} />
                <Line type="monotone" dataKey="audits" name="Audits" stroke="var(--color-success)" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
                <Line type="monotone" dataKey="vulnerabilities" name="Vulnérabilités" stroke="var(--color-danger)" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Activité récente */}
      <div className="cyber-card" style={{ marginBottom: '40px' }}>
        <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Activités récentes de la Plateforme</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.95rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(0, 212, 255, 0.15)', color: 'var(--color-primary)' }}>
                <th style={{ padding: '12px 16px' }}>Date</th>
                <th style={{ padding: '12px 16px' }}>Opérateur</th>
                <th style={{ padding: '12px 16px' }}>Action</th>
                <th style={{ padding: '12px 16px' }}>Description</th>
                <th style={{ padding: '12px 16px' }}>Adresse IP</th>
              </tr>
            </thead>
            <tbody>
              {recentActivity.map((log) => (
                <tr key={log.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', transition: 'background 0.2s' }} className="hover:bg-slate-800">
                  <td style={{ padding: '12px 16px', color: 'var(--color-text-muted)' }}>
                    {new Date(log.created_at).toLocaleString('fr-FR')}
                  </td>
                  <td style={{ padding: '12px 16px', fontWeight: 600 }}>{log.user}</td>
                  <td style={{ padding: '12px 16px' }}>
                    <span style={{
                      padding: '2px 8px',
                      background: 'rgba(0, 212, 255, 0.08)',
                      border: '1px solid rgba(0, 212, 255, 0.2)',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      fontFamily: 'var(--font-family-tech)',
                      textTransform: 'uppercase'
                    }}>
                      {log.action_type}
                    </span>
                  </td>
                  <td style={{ padding: '12px 16px' }}>{log.description}</td>
                  <td style={{ padding: '12px 16px', fontFamily: 'var(--font-family-code)', color: 'var(--color-text-muted)' }}>
                    {log.ip_address || '-'}
                  </td>
                </tr>
              ))}
              {recentActivity.length === 0 && (
                <tr>
                  <td colSpan={5} style={{ padding: '24px', textAlign: 'center', color: 'var(--color-text-muted)' }}>
                    Aucune activité enregistrée.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
