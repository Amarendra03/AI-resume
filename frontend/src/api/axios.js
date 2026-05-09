import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api/v1", 
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - will be set up by AuthContext
api.interceptors.request.use(
  (config) => {
    // Get session from sessionStorage (set by AuthContext)
    const sessionId = sessionStorage.getItem('session_id');
    
    if (!config.headers.Authorization && sessionId && sessionId !== 'undefined' && sessionId !== 'null') {
      config.headers.Authorization = `Session ${sessionId}`;
    }
    
    // Handle FormData
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


export default api;
