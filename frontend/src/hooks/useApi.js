import { useState, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

export const useApi = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const { logout } = useAuth();

  const request = useCallback(async (method, url, data = null, config = {}) => {
    setLoading(true);
    setError(null);

    try {
      const response = await api[method](url, data, config);
      return { success: true, data: response.data };
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 
                          err.response?.data?.message || 
                          'An error occurred';
      
      setError(errorMessage);

      if (err.response?.status === 401) {
        logout();
      }

      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  }, [logout]);

  const get = useCallback((url, config) => request('get', url, null, config), [request]);
  const post = useCallback((url, data, config) => request('post', url, data, config), [request]);
  const put = useCallback((url, data, config) => request('put', url, data, config), [request]);
  const patch = useCallback((url, data, config) => request('patch', url, data, config), [request]);
  const del = useCallback((url, config) => request('delete', url, null, config), [request]);

  return { loading, error, get, post, put, patch, delete: del };
};
