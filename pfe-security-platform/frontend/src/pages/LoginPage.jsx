import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, Link } from 'react-router-dom';
import { Shield, KeyRound, User, AlertCircle } from 'lucide-react';
import { loginStart, loginSuccess, loginFailure } from '../store/authSlice';
import axios from 'axios';

const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { loading, error } = useSelector((state) => state.auth);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!username || !password) return;

    dispatch(loginStart());
    try {
      const response = await axios.post('/api/auth/login/', { username, password });
      dispatch(loginSuccess(response.data));
      navigate('/');
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Erreur d\'authentification.';
      dispatch(loginFailure(errMsg));
    }
  };

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'var(--bg-main)',
      padding: '20px'
    }}>
      <div className="cyber-card" style={{ width: '100%', maxWidth: '420px', padding: '40px 30px' }}>
        <div style={{ textAlign: 'center', marginBottom: '30px' }}>
          <Shield size={48} color="var(--color-primary)" style={{
            filter: 'drop-shadow(0 0 8px var(--color-primary))',
            marginBottom: '15px'
          }} />
          <h2 style={{ fontSize: '2rem', marginBottom: '8px' }}>Authentification</h2>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem' }}>Plateforme d'Audit & Red Team</p>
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

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
                placeholder="Entrez votre nom d'utilisateur"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                style={{ paddingLeft: '40px' }}
                required
              />
            </div>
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

          <button
            type="submit"
            className="btn-cyber"
            style={{ width: '100%', marginTop: '10px', padding: '12px' }}
            disabled={loading}
          >
            {loading ? 'Connexion en cours...' : 'Se connecter'}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '25px', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          Pas encore de compte ?{' '}
          <Link to="/register" style={{ fontWeight: 600 }}>
            Créer un compte
          </Link>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
