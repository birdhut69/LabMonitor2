import { useState, useEffect } from 'react';

export const useAuth = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        console.log('Checking authentication...');
        const token = localStorage.getItem('token');
        const savedUser = localStorage.getItem('user');

        console.log('Auth check - token exists:', !!token, 'user exists:', !!savedUser);

        if (token && savedUser) {
          // Verify token with backend
          console.log('Verifying token with backend...');
          const response = await fetch('/api/auth/verify', {
            method: 'GET',
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json',
            },
          });

          console.log('Token verification response:', response.status, response.ok);

          if (response.ok) {
            const userData = JSON.parse(savedUser);
            setUser(userData);
            setIsAuthenticated(true);
            console.log('Authentication successful');
          } else {
            // Token is invalid, clear storage
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            setIsAuthenticated(false);
            setUser(null);
            console.log('Token invalid, cleared storage');
          }
        } else {
          setIsAuthenticated(false);
          setUser(null);
          console.log('No token or user found, not authenticated');
        }
      } catch (error) {
        console.error('Auth check error:', error);
        setIsAuthenticated(false);
        setUser(null);
      } finally {
        setLoading(false);
        console.log('Auth check complete, loading:', false);
      }
    };

    checkAuth();
  }, []);

  const login = async (username, password) => {
    try {
      console.log('Login attempt for username:', username);
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
      });

      console.log('Login response status:', response.status);

      if (response.ok) {
        const data = await response.json();
        console.log('Login successful, setting auth state...');
        localStorage.setItem('token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        setUser(data.user);
        setIsAuthenticated(true);
        console.log('Auth state updated - isAuthenticated: true, user:', data.user);
        return { success: true };
      } else {
        const error = await response.json();
        console.log('Login failed:', error);
        return { success: false, error: error.message || 'Login failed' };
      }
    } catch (error) {
      console.error('Login error:', error);
      return { success: false, error: 'Network error' };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsAuthenticated(false);
    setUser(null);
  };

  return {
    isAuthenticated,
    user,
    loading,
    login,
    logout,
  };
}; 