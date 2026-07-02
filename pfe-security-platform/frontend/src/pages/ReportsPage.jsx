import React, { useEffect, useState } from 'react';
import { FileText, Download, Target, Calendar, Info, RefreshCw } from 'lucide-react';
import api from '../services/api';

const ReportsPage = () => {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  const fetchReports = async () => {
    try {
      const res = await api.get('/reports/');
      setReports(res.data.results || res.data);
    } catch (err) {
      console.error("Failed to load reports list", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReports();
  }, []);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '35px' }}>
        <div>
          <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', textShadow: '0 0 8px rgba(0, 212, 255, 0.4)' }}>
            Rapports d'Audit de Sécurité
          </h1>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '1rem', marginTop: '5px' }}>
            Consultez, téléchargez et gérez tous les rapports générés au format PDF, CSV ou JSON
          </p>
        </div>
        
        <button className="btn-cyber" onClick={fetchReports}>
          <RefreshCw size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
          <span style={{ verticalAlign: 'middle' }}>Actualiser la liste</span>
        </button>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: 'var(--color-primary)' }}>
          <h3>CHARGEMENT DES RAPPORTS...</h3>
        </div>
      ) : (
        <div className="cyber-card" style={{ padding: '0px', overflow: 'hidden' }}>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.95rem' }}>
              <thead>
                <tr style={{ 
                  borderBottom: '1px solid rgba(0, 212, 255, 0.15)', 
                  color: 'var(--color-primary)', 
                  background: 'rgba(0, 212, 255, 0.02)' 
                }}>
                  <th style={{ padding: '16px 24px' }}>Cible d'Audit</th>
                  <th style={{ padding: '16px 24px' }}>Date de génération</th>
                  <th style={{ padding: '16px 24px' }}>Format</th>
                  <th style={{ padding: '16px 24px' }}>Généré par</th>
                  <th style={{ padding: '16px 24px' }}>Statut</th>
                  <th style={{ padding: '16px 24px' }}>Fichier</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((report) => (
                  <tr 
                    key={report.id} 
                    style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', transition: 'background 0.2s' }}
                    className="hover:bg-slate-800"
                  >
                    <td style={{ padding: '16px 24px', fontWeight: 600 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <Target size={16} color="var(--color-primary)" />
                        <span>{report.target_name}</span>
                      </div>
                    </td>
                    <td style={{ padding: '16px 24px', color: 'var(--color-text-muted)' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <Calendar size={14} />
                        <span>{new Date(report.created_at).toLocaleString('fr-FR')}</span>
                      </div>
                    </td>
                    <td style={{ padding: '16px 24px' }}>
                      <span style={{
                        padding: '2px 8px',
                        background: 'rgba(255,255,255,0.05)',
                        border: '1px solid rgba(255,255,255,0.1)',
                        borderRadius: '4px',
                        fontSize: '0.8rem',
                        fontWeight: 700,
                        textTransform: 'uppercase'
                      }}>
                        {report.report_type}
                      </span>
                    </td>
                    <td style={{ padding: '16px 24px', color: 'var(--color-text-muted)' }}>
                      {report.created_by_username || 'Système'}
                    </td>
                    <td style={{ padding: '16px 24px' }}>
                      <span className={`badge-cyber ${
                        report.status === 'completed' ? 'low' : report.status === 'running' ? 'medium' : 'critical'
                      }`}>
                        {report.status === 'completed' ? 'Prêt' : report.status === 'running' ? 'Génération' : 'Échoué'}
                      </span>
                    </td>
                    <td style={{ padding: '16px 24px' }}>
                      {report.file_path ? (
                        <a 
                          href={report.file_path} 
                          target="_blank" 
                          rel="noreferrer"
                          style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600 }}
                        >
                          <Download size={16} />
                          <span>Télécharger</span>
                        </a>
                      ) : (
                        <span style={{ color: 'var(--color-text-muted)', fontStyle: 'italic' }}>Génération en cours...</span>
                      )}
                    </td>
                  </tr>
                ))}
                {reports.length === 0 && (
                  <tr>
                    <td colSpan={6} style={{ padding: '40px', textAlign: 'center', color: 'var(--color-text-muted)' }}>
                      <FileText size={36} style={{ marginBottom: '10px', opacity: 0.5 }} />
                      <p>Aucun rapport généré. Rendez-vous sur la page de détails d'une cible pour en compiler un.</p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default ReportsPage;
