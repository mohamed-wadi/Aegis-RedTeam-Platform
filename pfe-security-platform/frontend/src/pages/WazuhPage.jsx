import React, { useEffect, useState } from 'react';
import { BellRing, RefreshCw, AlertTriangle, ShieldCheck, Search, Filter } from 'lucide-react';
import api from '../services/api';

const WazuhPage = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  
  // Filtres
  const [search, setSearch] = useState('');
  const [minLevel, setMinLevel] = useState('3');
  const [message, setMessage] = useState('');

  const fetchAlerts = async () => {
    try {
      const res = await api.get('/wazuh/alerts/');
      setAlerts(res.data.results || res.data);
    } catch (err) {
      console.error("Failed to load Wazuh alerts", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const handleForceSync = async () => {
    setSyncing(true);
    setMessage('Synchronisation avec le Wazuh Manager en cours...');
    try {
      const res = await api.post('/wazuh/alerts/sync/');
      setMessage(`Synchronisation réussie. ${res.data.synced_count} nouvelles alertes importées.`);
      fetchAlerts();
    } catch (err) {
      setMessage('Échec de connexion à l\'API du Wazuh Manager (utilisation des alertes simulées en base).');
      fetchAlerts();
    } finally {
      setSyncing(false);
    }
  };

  const filteredAlerts = alerts.filter(a => {
    const matchesSearch = a.description.toLowerCase().includes(search.toLowerCase()) || 
                          a.agent_name.toLowerCase().includes(search.toLowerCase()) ||
                          (a.full_log && a.full_log.toLowerCase().includes(search.toLowerCase()));
    const matchesLevel = a.level >= parseInt(minLevel);
    return matchesSearch && matchesLevel;
  });

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '35px' }}>
        <div>
          <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', textShadow: '0 0 8px rgba(0, 212, 255, 0.4)' }}>
            Supervision Sec-Ops & Wazuh SIEM
          </h1>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '1rem', marginTop: '5px' }}>
            Consultez les événements de sécurité et alertes IDS collectés par le Wazuh Manager
          </p>
        </div>
        
        <button className="btn-cyber" onClick={handleForceSync} disabled={syncing}>
          <RefreshCw size={16} className={syncing ? 'animate-spin' : ''} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
          <span style={{ verticalAlign: 'middle' }}>{syncing ? 'Sync active...' : 'Forcer la Sync'}</span>
        </button>
      </div>

      {message && (
        <div className="cyber-card" style={{ marginBottom: '30px', background: 'rgba(0, 212, 255, 0.05)', borderColor: 'var(--color-primary)' }}>
          <span style={{ fontWeight: 600, color: 'var(--color-primary)' }}>{message}</span>
        </div>
      )}

      {/* Barre de Filtres */}
      <div className="cyber-card" style={{ marginBottom: '30px', display: 'flex', gap: '20px', alignItems: 'center', flexWrap: 'wrap', padding: '16px 24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--color-primary)' }}>
          <Filter size={18} />
          <span style={{ fontFamily: 'var(--font-family-tech)', fontWeight: 600 }}>Filtres</span>
        </div>

        <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
          <Search size={18} color="rgba(0, 212, 255, 0.4)" style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }} />
          <input
            type="text"
            className="cyber-input"
            placeholder="Rechercher par description, payload, agent..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ paddingLeft: '40px', paddingTop: '8px', paddingBottom: '8px' }}
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)', whiteSpace: 'nowrap' }}>Niveau critique min :</span>
          <select 
            className="cyber-input" 
            value={minLevel} 
            onChange={(e) => setMinLevel(e.target.value)}
            style={{ width: '80px', paddingTop: '8px', paddingBottom: '8px', background: 'var(--bg-main)' }}
          >
            <option value="1">1</option>
            <option value="3">3</option>
            <option value="5">5</option>
            <option value="8">8</option>
            <option value="10">10</option>
            <option value="12">12</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: 'var(--color-primary)' }}>
          <h3>CHARGEMENT DES ALERTES...</h3>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
          {filteredAlerts.map((a) => {
            const isHighLevel = a.level >= 10;
            return (
              <div 
                key={a.id} 
                className="cyber-card" 
                style={{ 
                  borderLeftColor: isHighLevel ? 'var(--color-danger)' : 'var(--color-warning)',
                  background: isHighLevel ? 'rgba(255, 71, 87, 0.02)' : 'rgba(19, 26, 43, 0.75)'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '10px', marginBottom: '10px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    {isHighLevel ? (
                      <AlertTriangle color="var(--color-danger)" size={20} />
                    ) : (
                      <ShieldCheck color="var(--color-warning)" size={20} />
                    )}
                    <span style={{ fontSize: '1.1rem', fontWeight: 600, color: '#fff' }}>{a.description}</span>
                  </div>

                  <div style={{ display: 'flex', gap: '8px' }}>
                    <span className={`badge-cyber ${isHighLevel ? 'critical' : 'medium'}`}>
                      Niveau {a.level}
                    </span>
                    <span style={{
                      padding: '2px 8px',
                      background: 'rgba(255,255,255,0.05)',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '4px',
                      fontSize: '0.75rem',
                      color: 'var(--color-text-muted)'
                    }}>
                      Agent: {a.agent_name}
                    </span>
                  </div>
                </div>

                <div style={{
                  color: 'var(--color-text-muted)',
                  fontSize: '0.85rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: '12px'
                }}>
                  <span>ID Règle : {a.rule_id}</span>
                  <span>Date : {new Date(a.timestamp).toLocaleString('fr-FR')}</span>
                </div>

                {a.full_log && (
                  <pre style={{
                    background: '#0b0f19',
                    border: '1px solid rgba(255,255,255,0.05)',
                    borderRadius: '4px',
                    padding: '12px',
                    color: 'var(--color-text-muted)',
                    fontFamily: 'var(--font-family-code)',
                    fontSize: '0.8rem',
                    overflowX: 'auto',
                    whiteSpace: 'pre-wrap'
                  }}>
                    {a.full_log}
                  </pre>
                )}
              </div>
            );
          })}

          {filteredAlerts.length === 0 && (
            <div className="cyber-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--color-text-muted)' }}>
              <BellRing size={36} style={{ marginBottom: '10px', opacity: 0.5 }} />
              <p>Aucune alerte de sécurité ne correspond aux filtres appliqués.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default WazuhPage;
