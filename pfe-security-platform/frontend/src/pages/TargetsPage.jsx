import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Target, Plus, Search, Trash2, ArrowUpRight, HelpCircle } from 'lucide-react';
import api from '../services/api';

const TargetsPage = () => {
  const [targets, setTargets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  
  // États du formulaire de création
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState('');
  const [url, setUrl] = useState('');
  const [port, setPort] = useState(443);
  const [targetType, setTargetType] = useState('webapp');
  const [tags, setTags] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState(null);

  const navigate = useNavigate();

  const fetchTargets = async () => {
    try {
      const res = await api.get('/targets/');
      setTargets(res.data.results || res.data);
    } catch (err) {
      console.error("Failed to load targets", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTargets();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await api.post('/targets/', {
        name,
        url,
        port,
        target_type: targetType,
        tags,
        description
      });
      setShowForm(false);
      setName('');
      setUrl('');
      setPort(443);
      setTargetType('webapp');
      setTags('');
      setDescription('');
      fetchTargets();
    } catch (err) {
      setError(err.response?.data?.url || err.response?.data?.detail || 'Erreur lors de la création de la cible.');
    }
  };

  const handleDelete = async (id, e) => {
    e.stopPropagation();
    if (!window.confirm("Voulez-vous vraiment supprimer cette cible d'audit ?")) return;
    try {
      await api.delete(`/targets/${id}/`);
      fetchTargets();
    } catch (err) {
      console.error("Failed to delete target", err);
    }
  };

  const filteredTargets = targets.filter(t => 
    t.name.toLowerCase().includes(search.toLowerCase()) || 
    t.url.toLowerCase().includes(search.toLowerCase()) ||
    (t.ip_address && t.ip_address.includes(search))
  );

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '35px' }}>
        <div>
          <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', textShadow: '0 0 8px rgba(0, 212, 255, 0.4)' }}>
            Cibles d'Audit
          </h1>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '1rem', marginTop: '5px' }}>
            Enregistrez et gérez les applications, serveurs et APIs à auditer
          </p>
        </div>
        <button className="btn-cyber" onClick={() => setShowForm(!showForm)}>
          <Plus size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
          <span style={{ verticalAlign: 'middle' }}>Nouvelle Cible</span>
        </button>
      </div>

      {/* Formulaire de création */}
      {showForm && (
        <div className="cyber-card" style={{ marginBottom: '30px', borderLeftColor: 'var(--color-primary)' }}>
          <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', color: 'var(--color-primary)' }}>Enregistrer une nouvelle cible d'audit</h3>
          {error && <div style={{ color: 'var(--color-danger)', marginBottom: '15px', fontWeight: 600 }}>{error}</div>}
          
          <form onSubmit={handleCreate} style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '20px' }}>
            <div>
              <label className="cyber-label">Nom de la cible</label>
              <input type="text" className="cyber-input" placeholder="Ex: Boutique Juice Shop" value={name} onChange={(e) => setName(e.target.value)} required />
            </div>

            <div>
              <label className="cyber-label">URL / Nom de domaine</label>
              <input type="url" className="cyber-input" placeholder="Ex: http://192.168.122.20:3000" value={url} onChange={(e) => setUrl(e.target.value)} required />
            </div>

            <div>
              <label className="cyber-label">Port principal</label>
              <input type="number" className="cyber-input" value={port} onChange={(e) => setPort(parseInt(e.target.value))} required />
            </div>

            <div>
              <label className="cyber-label">Type de cible</label>
              <select className="cyber-input" value={targetType} onChange={(e) => setTargetType(e.target.value)} style={{ background: 'var(--bg-main)' }}>
                <option value="webapp">Application Web</option>
                <option value="api">API REST / GraphQL</option>
                <option value="server">Serveur / Hôte</option>
                <option value="network">Équipement Réseau</option>
              </select>
            </div>

            <div style={{ gridColumn: 'span 2' }}>
              <label className="cyber-label">Tags (séparés par des virgules)</label>
              <input type="text" className="cyber-input" placeholder="Ex: production, interne, ubuntu" value={tags} onChange={(e) => setTags(e.target.value)} />
            </div>

            <div style={{ gridColumn: 'span 2' }}>
              <label className="cyber-label">Description / Contexte technique</label>
              <textarea className="cyber-input" rows="3" placeholder="Informations complémentaires sur le système..." value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>

            <div style={{ gridColumn: 'span 2', display: 'flex', gap: '15px', justifyContent: 'flex-end', marginTop: '10px' }}>
              <button type="button" className="btn-cyber btn-cyber-danger" onClick={() => setShowForm(false)}>Annuler</button>
              <button type="submit" className="btn-cyber">Enregistrer la cible</button>
            </div>
          </form>
        </div>
      )}

      {/* Barre de recherche */}
      <div style={{ position: 'relative', marginBottom: '30px' }}>
        <Search size={20} color="rgba(0, 212, 255, 0.4)" style={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)' }} />
        <input
          type="text"
          className="cyber-input"
          placeholder="Rechercher une cible par nom, URL, ou adresse IP..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ paddingLeft: '50px', fontSize: '1.05rem' }}
        />
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: 'var(--color-primary)' }}>
          <h3>CHARGEMENT DES CIBLES...</h3>
        </div>
      ) : (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
          gap: '24px'
        }}>
          {filteredTargets.map((t) => {
            const scoreInfo = t.last_audit_score;
            return (
              <div 
                key={t.id} 
                className="cyber-card" 
                onClick={() => navigate(`/targets/${t.id}`)}
                style={{ cursor: 'pointer', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', minHeight: '220px' }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                    <span style={{
                      padding: '2px 8px',
                      background: 'rgba(0, 212, 255, 0.1)',
                      border: '1px solid rgba(0, 212, 255, 0.3)',
                      borderRadius: '4px',
                      fontSize: '0.75rem',
                      fontFamily: 'var(--font-family-tech)',
                      textTransform: 'uppercase'
                    }}>
                      {t.target_type}
                    </span>
                    <button 
                      onClick={(e) => handleDelete(t.id, e)}
                      style={{ background: 'transparent', border: 'none', color: 'var(--color-text-muted)', cursor: 'pointer' }}
                      onMouseEnter={(e) => e.currentTarget.style.color = 'var(--color-danger)'}
                      onMouseLeave={(e) => e.currentTarget.style.color = 'var(--color-text-muted)'}
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                  
                  <h3 style={{ fontSize: '1.3rem', color: '#fff', marginBottom: '5px' }}>{t.name}</h3>
                  <p style={{ fontFamily: 'var(--font-family-code)', fontSize: '0.85rem', color: 'var(--color-primary)', marginBottom: '8px' }}>
                    {t.url}
                  </p>
                  <p style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem', display: 'flex', gap: '15px' }}>
                    <span>IP: {t.ip_address || 'Non résolue'}</span>
                    <span>Port: {t.port}</span>
                  </p>
                </div>

                <div style={{ marginTop: '20px', paddingTop: '15px', borderTop: '1px solid rgba(255,255,255,0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    {scoreInfo ? (
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>Score:</span>
                        <span style={{
                          fontWeight: 700,
                          color: scoreInfo.score >= 80 ? 'var(--color-success)' : scoreInfo.score >= 50 ? 'var(--color-warning)' : 'var(--color-danger)',
                          fontSize: '1.1rem'
                        }}>
                          {scoreInfo.score}/100
                        </span>
                      </div>
                    ) : (
                      <span style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', fontStyle: 'italic' }}>Aucun audit</span>
                    )}
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '4px', color: 'var(--color-primary)', fontWeight: 600, fontSize: '0.9rem' }}>
                    <span>Détails</span>
                    <ArrowUpRight size={16} />
                  </div>
                </div>
              </div>
            );
          })}

          {filteredTargets.length === 0 && (
            <div style={{ gridColumn: 'span 3', textAlign: 'center', padding: '60px', color: 'var(--color-text-muted)' }} className="cyber-card">
              <HelpCircle size={48} style={{ marginBottom: '15px', opacity: 0.5 }} />
              <h3>Aucune cible d'audit enregistrée</h3>
              <p style={{ marginTop: '5px' }}>Enregistrez votre premier système à tester en utilisant le bouton en haut à droite.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TargetsPage;
