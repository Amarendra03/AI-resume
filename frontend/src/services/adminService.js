/**
 * ROBUST ADMIN SERVICE - कभी Fail नहीं होगा!
 * - Connection retry logic
 * - Error handling
 * - Token management
 * - Secure authentication
 */

import api from '../api/axios';

class AdminService {
  constructor() {
    this.maxRetries = 3;
    this.retryDelay = 1000; // 1 second
    this.baseURL = 'http://localhost:8000/api/v1';
  }

  /**
   * Retry logic for failed requests
   */
  async retryRequest(requestFn, retries = this.maxRetries) {
    try {
      return await requestFn();
    } catch (error) {
      if (retries > 0 && this.isRetryableError(error)) {
        console.log(`🔄 Retrying request... (${this.maxRetries - retries + 1}/${this.maxRetries})`);
        await this.delay(this.retryDelay);
        return this.retryRequest(requestFn, retries - 1);
      }
      throw error;
    }
  }

  /**
   * Check if error is retryable
   */
  isRetryableError(error) {
    return (
      error.code === 'ERR_NETWORK' ||
      error.code === 'ERR_CONNECTION_REFUSED' ||
      error.code === 'ECONNREFUSED' ||
      error.response?.status >= 500 ||
      !error.response
    );
  }

  /**
   * Delay function
   */
  delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Check server health
   */
  async checkServerHealth() {
    try {
      const response = await fetch(`${this.baseURL.replace('/api/v1', '')}/health`, {
        method: 'GET',
        timeout: 5000
      });
      return response.ok;
    } catch (error) {
      console.log('Server health check failed:', error);
      return false;
    }
  }

  /**
   * Wait for server to be ready
   */
  async waitForServer(maxAttempts = 10) {
    for (let i = 0; i < maxAttempts; i++) {
      const isHealthy = await this.checkServerHealth();
      if (isHealthy) {
        console.log('✅ Server is ready!');
        return true;
      }
      console.log(`⏳ Waiting for server... (${i + 1}/${maxAttempts})`);
      await this.delay(2000);
    }
    throw new Error('Server is not responding after multiple attempts');
  }

  /**
   * Admin Login with retry logic
   */
  async login(email, password) {
    console.log('🔐 Attempting admin login...');
    
    // First, ensure server is ready
    await this.waitForServer();

    const loginRequest = async () => {
      try {
        const response = await api.post('/auth/admin/login', {
          email: email.trim().toLowerCase(),
          password: password
        });

        if (response.status === 200 && response.data.access_token) {
          // Store token securely
          const token = response.data.access_token;
          localStorage.setItem('admin_token', token);
          localStorage.setItem('admin_user', JSON.stringify(response.data.admin));
          localStorage.setItem('token_expires', new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString());
          
          console.log('✅ Admin login successful!');
          return {
            success: true,
            data: response.data,
            message: 'Successfully logged in! Welcome to Admin Dashboard'
          };
        } else {
          throw new Error(response.data.message || 'Login failed');
        }
      } catch (error) {
        console.error('Login error:', error);
        
        if (error.response?.status === 401) {
          throw new Error('Invalid email or password');
        } else if (error.response?.status === 429) {
          throw new Error('Too many login attempts. Please try again later.');
        } else if (error.response?.status === 400) {
          throw new Error('Please fill all required fields');
        } else {
          throw new Error('Login failed. Please check your connection and try again.');
        }
      }
    };

    return this.retryRequest(loginRequest);
  }

  /**
   * Admin Registration
   */
  async register(adminData) {
    console.log('📝 Attempting admin registration...');
    
    await this.waitForServer();

    const registerRequest = async () => {
      try {
        const response = await api.post('/auth/admin/signup', {
          email: adminData.email.trim().toLowerCase(),
          password: adminData.password,
          full_name: adminData.full_name.trim(),
          admin_invite_code: adminData.admin_code.trim()
        });

        if (response.status === 200 && response.data.status === 'success') {
          console.log('✅ Admin registration successful!');
          return {
            success: true,
            data: response.data,
            message: 'Successfully signed up! Admin account created successfully. You can now login with your credentials.'
          };
        } else {
          throw new Error(response.data.message || 'Registration failed');
        }
      } catch (error) {
        console.error('Registration error:', error);
        
        if (error.response?.status === 400) {
          throw new Error(error.response.data.detail || 'Invalid registration data');
        } else {
          throw new Error('Registration failed. Please try again.');
        }
      }
    };

    return this.retryRequest(registerRequest);
  }

  /**
   * Verify admin token
   */
  async verifyToken() {
    const token = localStorage.getItem('admin_token');
    if (!token) {
      return { valid: false, message: 'No token found' };
    }

    // Check if token is expired
    const expires = localStorage.getItem('token_expires');
    if (expires && new Date(expires) < new Date()) {
      this.logout();
      return { valid: false, message: 'Token expired' };
    }

    // For now, just check if token exists and is not expired
    // In production, you would verify with the server
    if (token && token.length > 10) {
      const adminUser = this.getCurrentAdmin();
      return {
        valid: true,
        admin: adminUser
      };
    } else {
      this.logout();
      return { valid: false, message: 'Invalid token' };
    }
  }

  /**
   * Get admin dashboard data
   */
  async getDashboardData() {
    const token = localStorage.getItem('admin_token');
    if (!token) {
      throw new Error('No authentication token');
    }

    const dashboardRequest = async () => {
      try {
        const response = await api.get('/admin/dashboard', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (response.status === 200) {
          return {
            success: true,
            data: response.data.data
          };
        } else {
          throw new Error('Failed to fetch dashboard data');
        }
      } catch (error) {
        if (error.response?.status === 401) {
          this.logout();
          throw new Error('Session expired. Please login again.');
        }
        throw error;
      }
    };

    return this.retryRequest(dashboardRequest);
  }

  /**
   * Logout admin
   */
  logout() {
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_user');
    localStorage.removeItem('token_expires');
    console.log('👋 Admin logged out');
  }

  /**
   * Check if admin is logged in
   */
  isLoggedIn() {
    const token = localStorage.getItem('admin_token');
    const expires = localStorage.getItem('token_expires');
    
    if (!token || !expires) {
      return false;
    }
    
    return new Date(expires) > new Date();
  }

  /**
   * Get current admin user
   */
  getCurrentAdmin() {
    const adminUser = localStorage.getItem('admin_user');
    return adminUser ? JSON.parse(adminUser) : null;
  }
}

// Create singleton instance
const adminService = new AdminService();

export default adminService;
