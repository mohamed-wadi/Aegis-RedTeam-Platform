import React, { useEffect, useState } from 'react';
import { EyeOff, Play, Square, RefreshCw, AlertTriangle, CheckCircle, Globe, Shield } from 'lucide-react';
import api from '../services/api';

const StealthPage = () => {
  const [torConfig, setTorConfig] = useState(null);
  const [proxies, setProxies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState('');

  const fetchStealthData = async () => {
    try {
      // Charger le statut Tor
      const statusRes = await api.get('/stealth/tor/status/');
      setTorConfig(statusRes.data);

      // Charger les proxies
      const proxiesRes = await api.get('/stealth/proxies/');
      setProxies(proxiesRes.data.results || proxiesRes.data);
    } catch (err) {
      console.error("Failed to fetch stealth config", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStealthData();
  }, []);

  const handleStartTor = async () => {
    setActionLoading(true);
    setMessage('');
    try {
      const res = await api.post('/stealth/tor/start/');
      setMessage('Service Tor démarré avec succès.');
      fetchStealthData();
    } catch (err) {
      setMessage(err.response?.data?.message || 'Erreur lors du démarrage de Tor.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleStopTor = async () => {
    setActionLoading(true);
    setMessage('');
    try {
      const res = await api.post('/stealth/tor/stop/');
      setMessage('Service Tor arrêté.');
      fetchStealthData();
    } catch (err) {
      setMessage('Erreur lors de l\'arrêt de Tor.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleRenewTor = async () => {
    setActionLoading(true);
    setMessage('');
    try {
      const res = await api.post('/stealth/tor/renew/');
      setMessage(`Circuit Tor renouvelé. Nouvelle IP : ${res.data.ip || 'inconnue'}`);
      fetchStealthData();
    } catch (err) {
      setMessage('Erreur lors du renouvellement du circuit Tor.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleTestProxy = async (id) => {
    setMessage(`Test du proxy #${id} en cours...`);
    try {
      const res = await api.post(`/stealth/proxies/${id}/test/`);
      setMessage(`Proxy opérationnel. Latence : ${res.data.latency_ms}ms | IP : ${res.data.ip}`);
      fetchStealthData();
    } catch (err) {
      setMessage('Le test du proxy a échoué. Le serveur proxy est probablement hors ligne.');
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80vh', color: 'var(--color-primary)' }}>
        <h3>CHARGEMENT DES MODULES DE SÉCURITÉ...</h3>
      </div>
    );
  }

  const isTorActive = torConfig?.status === 'active';

  return (
    <div>
      <div style={{ marginBottom: '35px' }}>
        <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', textShadow: '0 0 8px rgba(0, 212, 255, 0.4)' }}>
          Mode Furtif & Anonymisation
        </h1>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '1rem', marginTop: '5px' }}>
          Configurez le routage anonyme (Tor, Proxychains) et la rotation d'empreintes navigateurs (User-Agents)
        </p>
      </div>

      {message && (
        <div className="cyber-card" style={{ marginBottom: '30px', background: 'rgba(0, 212, 255, 0.05)', borderColor: 'var(--color-primary)' }}>
          <span style={{ fontWeight: 600, color: 'var(--color-primary)' }}>{message}</span>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px' }}>
        {/* Contrôleur de réseau Tor */}
        <div className="cyber-card" style={{ borderLeftColor: isTorActive ? 'var(--color-success)' : 'var(--color-danger)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>Réseau d'anonymisation Tor</h3>
            <span className={`badge-cyber ${isTorActive ? 'low' : 'critical'}`}>
              {isTorActive ? 'ACTIF' : 'INACTIF'}
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '25px', color: 'var(--color-text-muted)', fontSize: '0.95rem' }}>
            <p>
              Statut du service : <b style={{ color: isTorActive ? 'var(--color-success)' : 'var(--color-danger)' }}>{torConfig?.status}</b>
            </p>
            <p>
              Adresse IP publique Tor : <b style={{ color: '#fff', fontFamily: 'var(--font-family-code)' }}>{torConfig?.current_ip || 'N/A'}</b>
            </p>
            <p>Port SOCKS : <b>9050</b> | Port de contrôle : <b>9051</b></p>
          </div>

          <div style={{ display: 'flex', gap: '15px', flexWrap: 'wrap' }}>
            {!isTorActive ? (
              <button className="btn-cyber" onClick={handleStartTor} disabled={actionLoading}>
                <Play size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                <span style={{ verticalAlign: 'middle' }}>Activer Tor</span>
              </button>
            ) : (
              <button className="btn-cyber btn-cyber-danger" onClick={handleStopTor} disabled={actionLoading}>
                <Square size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                <span style={{ verticalAlign: 'middle' }}>Désactiver Tor</span>
              </button>
            )}

            <button className="btn-cyber" onClick={handleRenewTor} disabled={actionLoading || !isTorActive}>
              <RefreshCw size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
              <span style={{ verticalAlign: 'middle' }}>Nouveau Circuit</span>
            </button>
          </div>
        </div>

        {/* Configuration Proxychains */}
        <div className="cyber-card">
          <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Réseau de Proxys / Proxychains</h3>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
            {proxies.map((proxy) => (
              <div 
                key={proxy.id} 
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.05)',
                  padding: '12px 16px',
                  borderRadius: '4px'
                }}
              >
                <div>
                  <span style={{ fontWeight: 600, color: '#fff' }}>{proxy.name}</span>
                  <p style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', fontFamily: 'var(--font-family-code)', marginTop: '3px' }}>
                    {proxy.protocol.toUpperCase()}://{proxy.host}:{proxy.port}
                  </p>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                  {proxy.latency_ms > 0 && (
                    <span style={{ fontSize: '0.85rem', color: 'var(--color-success)', fontWeight: 600 }}>
                      {proxy.latency_ms} ms
                    </span>
                  )}
                  <button className="btn-cyber" style={{ padding: '4px 10px', fontSize: '0.8rem' }} onClick={() => handleTestProxy(proxy.id)}>
                    Tester
                  </button>
                </div>
              </div>
            ))}

            {proxies.length === 0 && (
              <div style={{ textAlign: 'center', padding: '20px', color: 'var(--color-text-muted)' }}>
                Aucun serveur proxy configuré dans la base locale.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default StealthPage;
