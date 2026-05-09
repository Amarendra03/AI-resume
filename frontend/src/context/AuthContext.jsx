import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';
import toast from 'react-hot-toast';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Logout function
  const logout = useCallback(() => {
    // Clear sessionStorage
    sessionStorage.removeItem('session_id');
    sessionStorage.removeItem('token');
    sessionStorage.removeItem('user');
    
    // Clear localStorage (legacy)
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('session_id');
    
    // Reset state
    setSessionId(null);
    setUser(null);
    setIsAuthenticated(false);
  }, []);

  // Initialize authentication state from sessionStorage
  useEffect(() => {
    const initAuth = () => {
      try {
        const storedSessionId = sessionStorage.getItem('session_id');
        const storedUser = sessionStorage.getItem('user');

        if (storedSessionId && storedUser) {
          const parsedUser = JSON.parse(storedUser);
          setSessionId(storedSessionId);
          setUser(parsedUser);
          setIsAuthenticated(true);
        }
      } catch (error) {
        console.error('Error initializing auth:', error);
        logout();
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, [logout]);

  // Set up axios interceptor for authentication
  useEffect(() => {
    const interceptor = api.interceptors.request.use(
      (config) => {
        if (sessionId) {
          config.headers.Authorization = `Session ${sessionId}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    return () => api.interceptors.request.eject(interceptor);
  }, [sessionId]);

  // Set up response interceptor for handling 401s
  useEffect(() => {
    const interceptor = api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          console.log('🔴 Received 401 - Session expired or invalid, logging out');
          logout();
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );

    return () => api.interceptors.response.eject(interceptor);
  }, [logout]);

  const login = useCallback(async (email, password) => {
    try {
      const response = await api.post('/auth/user/login', { email, password });

      if (response.status === 200 && response.data.session_id) {
        const { session_id, user: userData, access_token } = response.data;
        
        // Store in sessionStorage
        sessionStorage.setItem('session_id', session_id);
        sessionStorage.setItem('user', JSON.stringify(userData));
        if (access_token) {
          sessionStorage.setItem('token', access_token);
          localStorage.setItem('token', access_token);
        }
        
        // Update state
        setSessionId(session_id);
        setUser(userData);
        setIsAuthenticated(true);
        
        return { success: true, user: userData };
      }
      
      return { success: false, error: 'Invalid response from server' };
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'Login failed';
      return { success: false, error: errorMessage };
    }
  }, []);

  const updateUser = useCallback((updatedUser) => {
    setUser(updatedUser);
    sessionStorage.setItem('user', JSON.stringify(updatedUser));
  }, []);

  const refreshUser = useCallback(async () => {
    if (!sessionId) return;

    try {
      const token = sessionStorage.getItem('token') || localStorage.getItem('token');
      const response = await api.get('/users/me', {
        headers: token ? { Authorization: `Bearer ${token}` } : undefined
      });
      if (response.data?.user) {
        updateUser(response.data.user);
      }
    } catch (error) {
      console.error('Error refreshing user data:', error);
    }
  }, [sessionId, updateUser]);

  const value = {
    user,
    sessionId,
    loading,
    isAuthenticated,
    login,
    logout,
    updateUser,
    refreshUser
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
