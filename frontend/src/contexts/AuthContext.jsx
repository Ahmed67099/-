import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { getMe } from '../api/auth';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('warshati_token');
    if (token) {
      getMe()
        .then(({ data }) => setUser(data.user))
        .catch(() => {
          localStorage.removeItem('warshati_token');
          localStorage.removeItem('warshati_user');
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const loginUser = useCallback((token, userData) => {
    localStorage.setItem('warshati_token', token);
    localStorage.setItem('warshati_user', JSON.stringify(userData));
    setUser(userData);
  }, []);

  const logoutUser = useCallback(() => {
    localStorage.removeItem('warshati_token');
    localStorage.removeItem('warshati_user');
    setUser(null);
  }, []);

  const refreshUser = useCallback((userData) => {
    setUser(userData);
    localStorage.setItem('warshati_user', JSON.stringify(userData));
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, loginUser, logoutUser, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be inside AuthProvider');
  return ctx;
};
