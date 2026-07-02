import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { useNavigate, Link } from 'react-router-dom';
import { Shield, KeyRound, User, Mail, AlertCircle, Building } from 'lucide-react';
import { loginSuccess } from '../store/authSlice';
import axios from 'axios';

const RegisterPage = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [company, setCompany] = useState('');
  const [password, setPassword] = useState('');
  const [password2, setPassword2] = useState('');
  const [role, setRole] = useState('auditor');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (password !== password2) {
      setError('Les mots de passe ne correspondent pas.');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('/api/auth/register/', {
        username,
        email,
        company,
        password,
        password2,
        role
      });
      dispatch(loginSuccess(response.data));
      navigate('/');
    } catch (err) {
      // Afficher les erreurs détaillées de validation Django
      const data = err.response?.data;
      let errMsg = 'Erreur lors de la création du compte.';
      if (data) {
        if (typeof data === 'object') {
          errMsg = Object.entries(data).map(([k, v]) => `${k}: ${v}`).join(', ');
        } else {
          errMsg = data;
        }
      }
      setError(errMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'var(--bg-main)',
      padding: '40px 20px'
    }}>
      <div className="cyber-card" style={{ width: '100%', maxWidth: '480px', padding: '40px 30px' }}>
        <div style={{ textAlign: 'center', marginBottom: '30px' }}>
          <Shield size={48} color="var(--color-primary)" style={{
            filter: 'drop-shadow(0 0 8px var(--color-primary))',
            marginBottom: '15px'
          }} />
          <h2 style={{ fontSize: '2rem', marginBottom: '8px' }}>Inscription</h2>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem' }}>Rejoindre la plateforme SEC-OPS</p>
        </div>

        {error && (
          <div style={{
            background: 'rgba(255, 71, 87, 0.1)',
            border: '1px solid var(--color-danger)',
            borderRadius: '4px',
            padding: '12px',
            color: 'var(--color-danger)',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            marginBottom: '20px',
            fontSize: '0.9rem'
          }}>
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
          <div>
            <label className="cyber-label">Nom d'utilisateur</label>
            <div style={{ position: 'relative' }}>
              <User size={18} color="rgba(0, 212, 255, 0.4)" style={{
                position: 'absolute',
                left: '12px',
                top: '50%',
                transform: 'translateY(-50%)'
              }} />
              <input
                type="text"
                className="cyber-input"
                placeholder="Ex: red_team_01"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                style={{ paddingLeft: '40px' }}
                required
              />
            </div>
          </div>

          <div>
            <label className="cyber-label">Adresse Email</label>
            <div style={{ position: 'relative' }}>
              <Mail size={18} color="rgba(0, 212, 255, 0.4)" style={{
                position: 'absolute',
                left: '12px',
                top: '50%',
                transform: 'translateY(-50%)'
              }} />
              <input
                type="email"
                className="cyber-input"
                placeholder="Ex: contact@entreprise.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                style={{ paddingLeft: '40px' }}
                required
              />
            </div>
          </div>

          <div>
            <label className="cyber-label">Entreprise (optionnel)</label>
            <div style={{ position: 'relative' }}>
              <Building size={18} color="rgba(0, 212, 255, 0.4)" style={{
                position: 'absolute',
                left: '12px',
                top: '50%',
                transform: 'translateY(-50%)'
              }} />
              <input
                type="text"
                className="cyber-input"
                placeholder="Ex: SecOps Corp"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                style={{ paddingLeft: '40px' }}
              />
            </div>
          </div>

          <div>
            <label className="cyber-label">Rôle initial</label>
            <select
              className="cyber-input"
              value={role}
              onChange={(e) => setRole(e.target.value)}
              style={{ background: 'var(--bg-main)' }}
            >
              <option value="auditor">Auditeur (Droits d'édition & scan)</option>
              <option value="viewer">Observateur (Lecture seule)</option>
            </select>
          </div>

          <div>
            <label className="cyber-label">Mot de passe</label>
            <div style={{ position: 'relative' }}>
              <KeyRound size={18} color="rgba(0, 212, 255, 0.4)" style={{
                position: 'absolute',
                left: '12px',
                top: '50%',
                transform: 'translateY(-50%)'
              }} />
              <input
                type="password"
                className="cyber-input"
                placeholder="Entrez votre mot de passe"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                style={{ paddingLeft: '40px' }}
                required
              />
            </div>
          </div>

          <div>
            <label className="cyber-label">Confirmer le mot de passe</label>
            <div style={{ position: 'relative' }}>
              <KeyRound size={18} color="rgba(0, 212, 255, 0.4)" style={{
                position: 'absolute',
                left: '12px',
                top: '50%',
                transform: 'translateY(-50%)'
              }} />
              <input
                type="password"
                className="cyber-input"
                placeholder="Confirmez votre mot de passe"
                value={password2}
                onChange={(e) => setPassword2(e.target.value)}
                style={{ paddingLeft: '40px' }}
                required
              />
            </div>
          </div>

          <button
            type="submit"
            className="btn-cyber"
            style={{ width: '100%', marginTop: '15px', padding: '12px' }}
            disabled={loading}
          >
            {loading ? 'Création du compte...' : 'S\'inscrire'}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '25px', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          Déjà un compte ?{' '}
          <Link to="/login" style={{ fontWeight: 600 }}>
            Se connecter
          </Link>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
