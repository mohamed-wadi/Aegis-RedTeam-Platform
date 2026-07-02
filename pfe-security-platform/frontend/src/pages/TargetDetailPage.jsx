import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Target, Shield, Terminal, Settings, Play, CheckCircle, AlertTriangle, FileText, Download, Copy, ExternalLink, RefreshCw } from 'lucide-react';
import api from '../services/api';

const TargetDetailPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [target, setTarget] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');
  
  // États de scans & polling
  const [scanning, setScanning] = useState(false);
  const [auditing, setAuditing] = useState(false);
  const [scanMessage, setScanMessage] = useState('');
  const [auditMessage, setAuditMessage] = useState('');
  
  // Données associées
  const [ports, setPorts] = useState([]);
  const [techs, setTechs] = useState([]);
  const [vulns, setVulns] = useState([]);
  const [selectedVuln, setSelectedVuln] = useState(null);
  const [advisorRecs, setAdvisorRecs] = useState([]);
  const [loadingAdvisor, setLoadingAdvisor] = useState(false);
  const [reports, setReports] = useState([]);
  
  const fetchTargetData = async () => {
    try {
      const res = await api.get(`/targets/${id}/`);
      setTarget(res.data);
      
      // Charger la découverte
      const discRes = await api.get(`/discovery/by_target/?target_id=${id}`);
      if (discRes.data && discRes.data.length > 0) {
        const lastDisc = discRes.data[0];
        setPorts(lastDisc.ports || []);
        setTechs(lastDisc.technologies || []);
        if (lastDisc.status === 'running') {
          setScanning(true);
          setScanMessage('Découverte en cours...');
        }
      }
      
      // Charger les audits & vulnérabilités
      const auditRes = await api.get(`/audits/?target=${id}`);
      if (auditRes.data && auditRes.data.results?.length > 0) {
        const lastAudit = auditRes.data.results[0];
        if (lastAudit.status === 'running') {
          setAuditing(true);
          setAuditMessage('Audit de sécurité en cours...');
        }
        
        // Charger les vulnérabilités de cet audit
        const vulnsRes = await api.get(`/audits/${lastAudit.id}/vulnerabilities/`);
        setVulns(vulnsRes.data || []);
      }
      
      // Charger les rapports
      const reportsRes = await api.get(`/reports/?target=${id}`);
      setReports(reportsRes.data.results || reportsRes.data);
      
    } catch (err) {
      console.error("Failed to load target details", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTargetData();
  }, [id]);

  // Polling si un scan de découverte ou d'audit tourne
  useEffect(() => {
    let interval = null;
    if (scanning || auditing) {
      interval = setInterval(() => {
        fetchTargetData();
      }, 5000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [scanning, auditing]);

  // Charger les conseils Red Team Advisor
  const fetchRedTeamAdvice = async () => {
    setLoadingAdvisor(true);
    try {
      const res = await api.post('/redteam/chains/advisor/', {
        target_id: id,
        current_access_level: 'none'
      });
      setAdvisorRecs(res.data.recommendations || []);
    } catch (err) {
      console.error("Failed to get Red Team advice", err);
    } finally {
      setLoadingAdvisor(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'advisor') {
      fetchRedTeamAdvice();
    }
  }, [activeTab]);

  const triggerDiscovery = async () => {
    setScanning(true);
    setScanMessage('Lancement de la découverte réseau...');
    try {
      await api.post('/discovery/', { target: id });
      fetchTargetData();
    } catch (err) {
      setScanMessage(err.response?.data?.error || 'Erreur lors du lancement.');
      setScanning(false);
    }
  };

  const triggerAudit = async () => {
    setAuditing(true);
    setAuditMessage('Lancement de l\'audit de vulnérabilité...');
    try {
      await api.post('/audits/', { target: id });
      fetchTargetData();
    } catch (err) {
      setAuditMessage(err.response?.data?.error || 'Erreur lors du lancement.');
      setAuditing(false);
    }
  };

  const triggerReport = async (format) => {
    try {
      await api.post('/reports/', { target: id, report_type: format });
      // Re-fetch reports
      setTimeout(() => {
        fetchTargetData();
      }, 2000);
    } catch (err) {
      console.error("Failed to generate report", err);
    }
  };

  if (loading || !target) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80vh', color: 'var(--color-primary)' }}>
        <h3>CHARGEMENT DE LA CIBLE...</h3>
      </div>
    );
  }

  const scoreInfo = target.last_audit_score;

  return (
    <div>
      {/* En-tête de la cible */}
      <div className="cyber-card" style={{ marginBottom: '30px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <span className="badge-cyber critical" style={{ fontSize: '0.75rem' }}>{target.target_type}</span>
              <span style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>Cible d'Audit #{target.id}</span>
            </div>
            <h2 style={{ fontSize: '2.2rem', color: '#fff', marginTop: '10px', marginBottom: '5px' }}>{target.name}</h2>
            <p style={{ fontFamily: 'var(--font-family-code)', color: 'var(--color-primary)', fontSize: '1.05rem' }}>{target.url}</p>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '5px' }}>
              IP résolue : <b>{target.ip_address || 'Aucune'}</b> | Port configuré : <b>{target.port}</b>
            </p>
          </div>

          <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
            {scoreInfo ? (
              <div style={{ textAlign: 'center', background: 'rgba(0, 212, 255, 0.05)', border: '1px solid rgba(0, 212, 255, 0.2)', borderRadius: '6px', padding: '15px 25px' }}>
                <p style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', textTransform: 'uppercase' }}>Score de sécurité</p>
                <h3 style={{
                  fontSize: '2.2rem',
                  fontWeight: 700,
                  marginTop: '5px',
                  color: scoreInfo.score >= 80 ? 'var(--color-success)' : scoreInfo.score >= 50 ? 'var(--color-warning)' : 'var(--color-danger)'
                }}>
                  {scoreInfo.score}/100
                </h3>
                <span style={{
                  fontSize: '0.75rem',
                  textTransform: 'uppercase',
                  fontWeight: 700,
                  color: scoreInfo.risk_level === 'critical' ? 'var(--color-danger)' : 'var(--color-text-muted)'
                }}>
                  Risque {scoreInfo.risk_level}
                </span>
              </div>
            ) : (
              <div className="cyber-card" style={{ padding: '15px' }}>
                <span style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)', fontStyle: 'italic' }}>Aucun audit réalisé</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Onglets */}
      <div style={{
        display: 'flex',
        borderBottom: '1px solid rgba(0, 212, 255, 0.15)',
        marginBottom: '30px',
        gap: '10px',
        overflowX: 'auto'
      }}>
        {[
          { id: 'overview', label: 'Vue d\'ensemble', icon: Target },
          { id: 'discovery', label: 'Découverte / Ports', icon: Settings },
          { id: 'audit', label: 'Vulnérabilités / Audit', icon: Shield },
          { id: 'advisor', label: 'Red Team Advisor', icon: Terminal },
          { id: 'reports', label: 'Rapports d\'Audit', icon: FileText }
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '12px 20px',
                background: isActive ? 'rgba(0, 212, 255, 0.08)' : 'transparent',
                border: 'none',
                borderBottom: isActive ? '3px solid var(--color-primary)' : '3px solid transparent',
                color: isActive ? 'var(--color-primary)' : 'var(--color-text-muted)',
                fontFamily: 'var(--font-family-tech)',
                fontWeight: 600,
                fontSize: '1rem',
                textTransform: 'uppercase',
                cursor: 'pointer',
                transition: 'all 0.2s',
                whiteSpace: 'nowrap'
              }}
            >
              <Icon size={16} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Contenu de l'onglet actif */}
      <div>
        {/* TABS OVERVIEW */}
        {activeTab === 'overview' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div className="cyber-card">
              <h3 style={{ fontSize: '1.2rem', marginBottom: '15px', color: 'var(--color-primary)' }}>Description de la Cible</h3>
              <p style={{ color: 'var(--color-text-main)', fontSize: '1rem', lineHeight: '1.6' }}>
                {target.description || "Aucune description technique enregistrée pour cette cible d'audit."}
              </p>
              
              {target.tags && (
                <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', marginTop: '20px' }}>
                  {target.tag_list.map((tag, idx) => (
                    <span key={idx} style={{
                      padding: '2px 8px',
                      background: 'rgba(255, 255, 255, 0.05)',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      color: 'var(--color-text-muted)'
                    }}>
                      #{tag}
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '24px' }}>
              <div className="cyber-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '15px', color: 'var(--color-primary)' }}>Actions rapides</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                  <button className="btn-cyber" onClick={triggerDiscovery} disabled={scanning}>
                    <Play size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                    <span style={{ verticalAlign: 'middle' }}>{scanning ? 'Découverte active...' : 'Lancer la Découverte'}</span>
                  </button>
                  <button className="btn-cyber" onClick={triggerAudit} disabled={auditing}>
                    <Shield size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                    <span style={{ verticalAlign: 'middle' }}>{auditing ? 'Audit actif...' : 'Lancer l\'Audit Sec'}</span>
                  </button>
                  <button className="btn-cyber" onClick={() => navigate('/exploitation', { state: { targetId: id, targetUrl: target.url } })}>
                    <Terminal size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                    <span style={{ verticalAlign: 'middle' }}>Ouvrir Terminal d'Exploit</span>
                  </button>
                </div>
              </div>

              <div className="cyber-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '15px', color: 'var(--color-primary)' }}>Résumé de vulnérabilités</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '6px' }}>
                    <span style={{ color: 'var(--color-danger)', fontWeight: 600 }}>Critique</span>
                    <span>{vulns.filter(v => v.severity === 'critical').length}</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '6px' }}>
                    <span style={{ color: 'var(--color-warning)', fontWeight: 600 }}>Élevée</span>
                    <span>{vulns.filter(v => v.severity === 'high').length}</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '6px' }}>
                    <span style={{ color: '#ffa502', fontWeight: 600 }}>Moyenne</span>
                    <span>{vulns.filter(v => v.severity === 'medium').length}</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '6px' }}>
                    <span style={{ color: 'var(--color-success)', fontWeight: 600 }}>Faible</span>
                    <span>{vulns.filter(v => v.severity === 'low').length}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TABS DISCOVERY */}
        {activeTab === 'discovery' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div className="cyber-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>Scan de Découverte (nmap + whatweb)</h3>
                <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '5px' }}>
                  Scanne les ports TCP 1-10000 et détecte les technologies de l'application web cible.
                </p>
              </div>
              <button className="btn-cyber" onClick={triggerDiscovery} disabled={scanning}>
                <RefreshCw size={16} className={scanning ? 'animate-spin' : ''} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                <span style={{ verticalAlign: 'middle' }}>{scanning ? 'Scan en cours...' : 'Déclencher la Découverte'}</span>
              </button>
            </div>

            {scanMessage && (
              <div className="cyber-card" style={{ background: 'rgba(0, 212, 255, 0.05)', borderColor: 'var(--color-primary)' }}>
                <span style={{ fontWeight: 600, color: 'var(--color-primary)' }}>{scanMessage}</span>
              </div>
            )}

            <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '24px' }}>
              {/* Ports ouverts */}
              <div className="cyber-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Ports ouverts ({ports.length})</h3>
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
                    <thead>
                      <tr style={{ borderBottom: '1px solid rgba(0, 212, 255, 0.15)', color: 'var(--color-primary)' }}>
                        <th style={{ padding: '8px 12px' }}>Port</th>
                        <th style={{ padding: '8px 12px' }}>Service</th>
                        <th style={{ padding: '8px 12px' }}>Version</th>
                        <th style={{ padding: '8px 12px' }}>Produit</th>
                      </tr>
                    </thead>
                    <tbody>
                      {ports.map((p, idx) => (
                        <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                          <td style={{ padding: '8px 12px', fontWeight: 600 }}>{p.port_number}/{p.protocol.toUpperCase()}</td>
                          <td style={{ padding: '8px 12px' }}>
                            <span style={{ padding: '2px 6px', background: 'rgba(255,255,255,0.05)', borderRadius: '3px', fontSize: '0.8rem' }}>
                              {p.service_name || 'unknown'}
                            </span>
                          </td>
                          <td style={{ padding: '8px 12px', color: 'var(--color-text-muted)' }}>{p.service_version || '-'}</td>
                          <td style={{ padding: '8px 12px' }}>{p.service_product || '-'}</td>
                        </tr>
                      ))}
                      {ports.length === 0 && (
                        <tr>
                          <td colSpan={4} style={{ padding: '20px', textAlign: 'center', color: 'var(--color-text-muted)' }}>
                            Aucun port ouvert n'a encore été détecté.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Technologies web */}
              <div className="cyber-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Technologies identifiées ({techs.length})</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {techs.map((t, idx) => (
                    <div key={idx} style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      background: 'rgba(255,255,255,0.03)',
                      border: '1px solid rgba(255,255,255,0.05)',
                      padding: '12px 16px',
                      borderRadius: '4px'
                    }}>
                      <div>
                        <span style={{ fontWeight: 600, color: '#fff', fontSize: '0.95rem' }}>{t.name}</span>
                        {t.version && <span style={{ marginLeft: '10px', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>v{t.version}</span>}
                      </div>
                      <span className="badge-cyber low" style={{ fontSize: '0.7rem' }}>
                        {t.category_display || t.category}
                      </span>
                    </div>
                  ))}
                  {techs.length === 0 && (
                    <p style={{ textAlign: 'center', color: 'var(--color-text-muted)', padding: '20px' }}>
                      Aucune technologie web détectée.
                    </p>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TABS AUDIT / VULNERABILITIES */}
        {activeTab === 'audit' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div className="cyber-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>Audit de vulnérabilités (7 modules OWASP)</h3>
                <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '5px' }}>
                  Analyse les headers, cookies, TLS, répertoires exposés, formulaires et mauvaises configurations.
                </p>
              </div>
              <button className="btn-cyber" onClick={triggerAudit} disabled={auditing}>
                <RefreshCw size={16} className={auditing ? 'animate-spin' : ''} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                <span style={{ verticalAlign: 'middle' }}>{auditing ? 'Audit en cours...' : 'Déclencher l\'Audit'}</span>
              </button>
            </div>

            {auditMessage && (
              <div className="cyber-card" style={{ background: 'rgba(0, 212, 255, 0.05)', borderColor: 'var(--color-primary)' }}>
                <span style={{ fontWeight: 600, color: 'var(--color-primary)' }}>{auditMessage}</span>
              </div>
            )}

            <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '24px' }}>
              {/* Liste des vulnérabilités */}
              <div className="cyber-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Faiblesses identifiées ({vulns.length})</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {vulns.map((v) => (
                    <div 
                      key={v.id} 
                      onClick={() => setSelectedVuln(v)}
                      style={{
                        padding: '16px',
                        border: '1px solid rgba(255,255,255,0.05)',
                        borderRadius: '4px',
                        cursor: 'pointer',
                        background: selectedVuln?.id === v.id ? 'rgba(0, 212, 255, 0.05)' : 'rgba(255, 255, 255, 0.02)',
                        borderColor: selectedVuln?.id === v.id ? 'var(--color-primary)' : 'rgba(255,255,255,0.05)',
                        transition: 'all 0.2s',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                      }}
                    >
                      <div>
                        <span className={`badge-cyber ${v.severity}`} style={{ marginRight: '10px' }}>
                          {v.severity}
                        </span>
                        <span style={{ color: '#fff', fontWeight: 600, fontSize: '0.95rem' }}>{v.name}</span>
                      </div>
                      <span style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>{v.check_name}</span>
                    </div>
                  ))}
                  {vulns.length === 0 && (
                    <p style={{ textAlign: 'center', color: 'var(--color-text-muted)', padding: '20px' }}>
                      Aucune vulnérabilité n'a encore été détectée.
                    </p>
                  )}
                </div>
              </div>

              {/* Détails de la vulnérabilité sélectionnée */}
              <div className="cyber-card">
                {selectedVuln ? (
                  <div>
                    <h3 style={{ fontSize: '1.2rem', color: '#fff', marginBottom: '15px' }}>{selectedVuln.name}</h3>
                    <div style={{ marginBottom: '15px' }}>
                      <span className={`badge-cyber ${selectedVuln.severity}`} style={{ marginRight: '10px' }}>
                        Sévérité : {selectedVuln.severity}
                      </span>
                      <span style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
                        Module : {selectedVuln.check_name}
                      </span>
                    </div>
                    
                    <div style={{ marginBottom: '20px' }}>
                      <label style={{ fontSize: '0.85rem', color: 'var(--color-primary)', fontWeight: 600, display: 'block', marginBottom: '5px' }}>
                        URL AFFECTÉE
                      </label>
                      <p style={{ fontFamily: 'var(--font-family-code)', fontSize: '0.9rem', color: 'var(--color-text-main)' }}>
                        {selectedVuln.affected_url}
                      </p>
                    </div>

                    <div style={{ marginBottom: '20px' }}>
                      <label style={{ fontSize: '0.85rem', color: 'var(--color-primary)', fontWeight: 600, display: 'block', marginBottom: '5px' }}>
                        DESCRIPTION
                      </label>
                      <p style={{ fontSize: '0.95rem', color: 'var(--color-text-muted)', lineHeight: '1.5' }}>
                        {selectedVuln.description}
                      </p>
                    </div>

                    <div style={{ marginBottom: '20px' }}>
                      <label style={{ fontSize: '0.85rem', color: 'var(--color-primary)', fontWeight: 600, display: 'block', marginBottom: '5px' }}>
                        SOLUTION DE REMÉDIATION
                      </label>
                      <p style={{ fontSize: '0.95rem', color: 'var(--color-success)', lineHeight: '1.5' }}>
                        {selectedVuln.remediation}
                      </p>
                    </div>

                    {selectedVuln.evidence && (
                      <div style={{ marginBottom: '20px' }}>
                        <label style={{ fontSize: '0.85rem', color: 'var(--color-primary)', fontWeight: 600, display: 'block', marginBottom: '5px' }}>
                          PREUVE DU TEST (EVIDENCE)
                        </label>
                        <pre style={{
                          background: '#0b0f19',
                          border: '1px solid rgba(255,255,255,0.05)',
                          borderRadius: '4px',
                          padding: '12px',
                          color: '#f1f2f6',
                          fontFamily: 'var(--font-family-code)',
                          fontSize: '0.8rem',
                          overflowX: 'auto',
                          whiteSpace: 'pre-wrap'
                        }}>
                          {selectedVuln.evidence}
                        </pre>
                      </div>
                    )}
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', minHeight: '300px', color: 'var(--color-text-muted)' }}>
                    <Shield size={36} style={{ marginBottom: '10px', opacity: 0.5 }} />
                    <p>Sélectionnez une vulnérabilité pour afficher ses détails, preuves et recommandations.</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* TABS RED TEAM ADVISOR */}
        {activeTab === 'advisor' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div className="cyber-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>Red Team AI Advisor</h3>
                <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '5px' }}>
                  Analyse heuristique de la kill chain. Propose la prochaine action d'exploitation la plus furtive et efficace.
                </p>
              </div>
              <button className="btn-cyber" onClick={fetchRedTeamAdvice} disabled={loadingAdvisor}>
                <RefreshCw size={16} className={loadingAdvisor ? 'animate-spin' : ''} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                <span style={{ verticalAlign: 'middle' }}>{loadingAdvisor ? 'Analyse...' : 'Relancer l\'Analyse'}</span>
              </button>
            </div>

            {loadingAdvisor ? (
              <div style={{ textAlign: 'center', padding: '40px', color: 'var(--color-primary)' }}>
                <h3>CORRÉLATION DES DONNÉES EN COURS...</h3>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                {advisorRecs.map((rec, idx) => (
                  <div key={idx} className="cyber-card" style={{ borderLeftColor: rec.priority === 1 ? 'var(--color-danger)' : 'var(--color-primary)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '10px', marginBottom: '15px' }}>
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <span style={{
                            padding: '1px 6px',
                            background: 'var(--color-accent)',
                            borderRadius: '3px',
                            fontSize: '0.75rem',
                            fontFamily: 'var(--font-family-tech)',
                            fontWeight: 700,
                            color: '#fff'
                          }}>
                            PRIORITÉ {rec.priority}
                          </span>
                          <span style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
                            Catégorie : {rec.category.toUpperCase()}
                          </span>
                        </div>
                        <h4 style={{ fontSize: '1.2rem', color: '#fff', marginTop: '8px' }}>{rec.title}</h4>
                      </div>

                      <div style={{ display: 'flex', gap: '10px' }}>
                        <span className="badge-cyber low" style={{ fontSize: '0.7rem' }}>
                          MITRE: {rec.mitre_technique_id}
                        </span>
                        <span className="badge-cyber medium" style={{ fontSize: '0.7rem' }}>
                          Risque: {rec.risk.toUpperCase()}
                        </span>
                      </div>
                    </div>

                    <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginBottom: '15px', lineHeight: '1.5' }}>
                      {rec.description}
                    </p>

                    <div style={{
                      background: 'var(--bg-main)',
                      borderRadius: '4px',
                      padding: '12px 16px',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      fontFamily: 'var(--font-family-code)',
                      fontSize: '0.85rem',
                      border: '1px solid rgba(0, 212, 255, 0.1)'
                    }}>
                      <span style={{ color: 'var(--color-primary)', overflowX: 'auto', marginRight: '15px' }}>
                        {rec.command}
                      </span>
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(rec.command);
                          alert('Commande copiée dans le presse-papiers !');
                        }}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: 'var(--color-text-muted)',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '6px'
                        }}
                        onMouseEnter={(e) => e.currentTarget.style.color = 'var(--color-primary)'}
                        onMouseLeave={(e) => e.currentTarget.style.color = 'var(--color-text-muted)'}
                      >
                        <Copy size={14} />
                        <span>Copier</span>
                      </button>
                    </div>
                  </div>
                ))}

                {advisorRecs.length === 0 && (
                  <div className="cyber-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--color-text-muted)' }}>
                    Aucune recommandation disponible. Réalisez d'abord une découverte et un audit.
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* TABS REPORTS */}
        {activeTab === 'reports' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div className="cyber-card">
              <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Générer un nouveau rapport d'audit</h3>
              <div style={{ display: 'flex', gap: '15px', flexWrap: 'wrap' }}>
                <button className="btn-cyber" onClick={() => triggerReport('pdf')}>
                  <FileText size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                  <span style={{ verticalAlign: 'middle' }}>Rapport Livre PDF</span>
                </button>
                <button className="btn-cyber" onClick={() => triggerReport('csv')}>
                  <FileText size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                  <span style={{ verticalAlign: 'middle' }}>Données CSV</span>
                </button>
                <button className="btn-cyber" onClick={() => triggerReport('json')}>
                  <FileText size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                  <span style={{ verticalAlign: 'middle' }}>Rapport JSON</span>
                </button>
              </div>
            </div>

            <div className="cyber-card">
              <h3 style={{ fontSize: '1.1rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Fichiers de rapports disponibles ({reports.length})</h3>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.95rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid rgba(0, 212, 255, 0.15)', color: 'var(--color-primary)' }}>
                      <th style={{ padding: '12px 16px' }}>Date de création</th>
                      <th style={{ padding: '12px 16px' }}>Format</th>
                      <th style={{ padding: '12px 16px' }}>Statut</th>
                      <th style={{ padding: '12px 16px' }}>Lien de téléchargement</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reports.map((r) => (
                      <tr key={r.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                        <td style={{ padding: '12px 16px', color: 'var(--color-text-muted)' }}>
                          {new Date(r.created_at).toLocaleString('fr-FR')}
                        </td>
                        <td style={{ padding: '12px 16px', fontWeight: 600 }}>
                          <span style={{ textTransform: 'uppercase' }}>{r.report_type}</span>
                        </td>
                        <td style={{ padding: '12px 16px' }}>
                          <span className={`badge-cyber ${r.status === 'completed' ? 'low' : r.status === 'running' ? 'medium' : 'critical'}`}>
                            {r.status === 'completed' ? 'Généré' : r.status === 'running' ? 'En cours' : 'Échoué'}
                          </span>
                        </td>
                        <td style={{ padding: '12px 16px' }}>
                          {r.file_path ? (
                            <a 
                              href={r.file_path} 
                              target="_blank" 
                              rel="noreferrer"
                              style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600 }}
                            >
                              <Download size={16} />
                              <span>Télécharger</span>
                            </a>
                          ) : (
                            <span style={{ color: 'var(--color-text-muted)', fontStyle: 'italic' }}>Non disponible</span>
                          )}
                        </td>
                      </tr>
                    ))}
                    {reports.length === 0 && (
                      <tr>
                        <td colSpan={4} style={{ padding: '20px', textAlign: 'center', color: 'var(--color-text-muted)' }}>
                          Aucun rapport généré pour cette cible d'audit.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default TargetDetailPage;
