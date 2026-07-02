import axios from 'axios';
import { store } from '../store';
import { logout, loginSuccess } from '../store/authSlice';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercepteur pour injecter le token d'accès
api.interceptors.request.use(
  (config) => {
    const token = store.getState().auth.token;
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Intercepteur pour gérer l'expiration du token et le rafraîchissement
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // Si l'erreur est 401 et que ce n'est pas déjà une tentative de refresh
    if (error.response && error.response.status === 401 && !originalRequest._retry && originalRequest.url !== '/auth/token/refresh/') {
      originalRequest._retry = true;
      const refreshToken = store.getState().auth.refreshToken;
      
      if (refreshToken) {
        try {
          // Tenter de rafraîchir le token
          const res = await axios.post('/api/auth/token/refresh/', { refresh: refreshToken });
          
          if (res.status === 200) {
            const user = store.getState().auth.user;
            // Mettre à jour le store
            store.dispatch(loginSuccess({
              access: res.data.access,
              refresh: refreshToken,
              user: user
            }));
            
            // Re-tenter la requête d'origine avec le nouveau token
            originalRequest.headers['Authorization'] = `Bearer ${res.data.access}`;
            return api(originalRequest);
          }
        } catch (refreshError) {
          // Si le refresh échoue, déconnexion forcée
          store.dispatch(logout());
          return Promise.reject(refreshError);
        }
      } else {
        store.dispatch(logout());
      }
    }
    
    return Promise.reject(error);
  }
);

export default api;
