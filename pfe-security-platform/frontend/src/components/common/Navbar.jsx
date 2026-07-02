import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { Shield, LogOut, User } from 'lucide-react';
import { logout } from '../../store/authSlice';
import api from '../../services/api';

const Navbar = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector((state) => state.auth);

  const handleLogout = async () => {
    try {
      const refresh = localStorage.getItem('refresh_token');
      await api.post('/auth/logout/', { refresh });
    } catch (e) {
      // Ignorer
    }
    dispatch(logout());
    navigate('/login');
  };

  return (
    <nav style={{
      height: '60px',
      background: 'var(--bg-sidebar)',
      borderBottom: '1px solid rgba(0, 212, 255, 0.15)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 24px',
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      zIndex: 100,
      boxShadow: '0 2px 10px rgba(0,0,0,0.3)'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer' }} onClick={() => navigate('/')}>
        <Shield color="var(--color-primary)" size={26} style={{ filter: 'drop-shadow(0 0 4px var(--color-primary))' }} />
        <span style={{
          fontFamily: 'var(--font-family-tech)',
          fontSize: '1.4rem',
          fontWeight: 700,
          letterSpacing: '1px',
          background: 'linear-gradient(90deg, #fff, var(--color-primary))',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent'
        }}>
          SEC-OPS PLATFORM
        </span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        {user && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              background: 'rgba(0, 212, 255, 0.1)',
              border: '1px solid rgba(0, 212, 255, 0.3)',
              borderRadius: '4px',
              padding: '4px 10px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'flex-end'
            }}>
              <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{user.username}</span>
              <span style={{
                fontSize: '0.7rem',
                color: user.profile?.role === 'admin' ? 'var(--color-accent)' : 'var(--color-primary)',
                textTransform: 'uppercase',
                fontWeight: 700
              }}>
                {user.profile?.role === 'admin' ? 'Administrateur' : user.profile?.role === 'auditor' ? 'Auditeur' : 'Observateur'}
              </span>
            </div>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              background: 'rgba(0, 212, 255, 0.2)',
              border: '1px solid var(--color-primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <User size={18} color="var(--color-primary)" />
            </div>
          </div>
        )}

        <button 
          onClick={handleLogout}
          style={{
            background: 'transparent',
            border: 'none',
            color: 'var(--color-text-muted)',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            fontSize: '0.95rem',
            transition: 'color 0.2s'
          }}
          onMouseEnter={(e) => e.currentTarget.style.color = 'var(--color-danger)'}
          onMouseLeave={(e) => e.currentTarget.style.color = 'var(--color-text-muted)'}
        >
          <LogOut size={18} />
          <span>Quitter</span>
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
