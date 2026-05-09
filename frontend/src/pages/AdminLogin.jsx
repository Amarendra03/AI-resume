import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Shield, Mail, Lock, Eye, EyeOff, Sparkles, ArrowRight,
  AlertTriangle, CheckCircle, RefreshCw, Wifi, WifiOff
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import adminService from '../services/adminService';
import toast from 'react-hot-toast';
import { renderError } from '../utils/errorUtils';

const AdminLogin = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [serverStatus, setServerStatus] = useState('checking'); // checking, online, offline
  const [retryCount, setRetryCount] = useState(0);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // Check server status on component mount
  useEffect(() => {
    checkServerStatus();
  }, []);

  const checkServerStatus = async () => {
    setServerStatus('checking');
    try {
      const isHealthy = await adminService.checkServerHealth();
      setServerStatus(isHealthy ? 'online' : 'offline');
    } catch (error) {
      setServerStatus('offline');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setRetryCount(0);

    try {
      console.log('🚀 Starting admin login process...');
      
      const result = await adminService.login(formData.email, formData.password);
      
      if (result.success) {
        toast.success('🎉 Successfully logged in! Welcome to Admin Dashboard');
        setServerStatus('online');
        navigate('/admin/dashboard');
      } else {
        toast.error(result.message || 'Login failed');
      }
    } catch (error) {
      console.error('Login error:', error);
      setRetryCount(prev => prev + 1);
      
      if (error.message.includes('Server is not responding')) {
        setServerStatus('offline');
        toast.error('🔴 Server is not responding. Please check if the backend is running.');
      } else {
        toast.error(`❌ ${renderError(error.message || error)}`);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleRetryConnection = async () => {
    setIsLoading(true);
    try {
      await adminService.waitForServer();
      setServerStatus('online');
      toast.success('✅ Server connection restored!');
    } catch (error) {
      setServerStatus('offline');
      toast.error('❌ Still unable to connect to server');
    } finally {
      setIsLoading(false);
    }
  };

  const adminBenefits = [
    "Full platform control and management",
    "User activity monitoring and analytics",
    "Content moderation and security tools",
    "Advanced reporting and insights",
    "System configuration management"
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center p-4">
      {/* Background Elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-20 left-10 w-32 h-32 bg-red-500/10 rounded-full blur-3xl animate-float"></div>
        <div className="absolute bottom-20 right-10 w-40 h-40 bg-blue-500/10 rounded-full blur-3xl animate-float" style={{ animationDelay: '2s' }}></div>
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-60 h-60 bg-purple-500/5 rounded-full blur-3xl animate-float" style={{ animationDelay: '4s' }}></div>
      </div>

      <div className="relative z-10 w-full max-w-6xl">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Side - Admin Benefits */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
            className="hidden lg:block"
          >
            <div className="card p-8 h-full">
              <motion.div
                initial={{ scale: 0.8 }}
                animate={{ scale: 1 }}
                transition={{ duration: 0.5, delay: 0.2 }}
                className="inline-flex items-center gap-2 bg-red-500/10 border border-red-500/20 rounded-full px-4 py-2 mb-6"
              >
                <Shield className="w-4 h-4 text-red-400" />
                <span className="text-red-400 text-sm font-medium">Administrative Access</span>
              </motion.div>

              <h2 className="text-3xl font-bold text-white mb-6">
                Welcome to <span className="gradient-text">Admin Panel</span>
              </h2>
              
              <p className="text-dark-300 mb-8 leading-relaxed">
                Access powerful administrative tools to manage users, monitor platform activity, and ensure system security.
              </p>

              <div className="space-y-4 mb-8">
                {adminBenefits.map((benefit, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                    className="flex items-center gap-3"
                  >
                    <div className="w-6 h-6 bg-red-500 rounded-full flex items-center justify-center">
                      <CheckCircle className="w-4 h-4 text-white" />
                    </div>
                    <span className="text-dark-200">{benefit}</span>
                  </motion.div>
                ))}
              </div>

              <div className="bg-gradient-to-r from-red-500/10 to-blue-500/10 border border-red-500/20 rounded-lg p-6">
                <div className="flex items-center gap-4 mb-4">
                  <div className="w-12 h-12 bg-gradient-to-r from-red-500 to-blue-500 rounded-full flex items-center justify-center">
                    <AlertTriangle className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <div className="font-semibold text-white">Security Notice</div>
                    <div className="text-dark-400 text-sm">Admin access only</div>
                  </div>
                </div>
                <p className="text-dark-300 text-sm">
                  This area is restricted to authorized administrators only. Unauthorized access attempts will be logged and reported.
                </p>
              </div>
            </div>
          </motion.div>

          {/* Right Side - Login Form */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
            className="flex items-center justify-center"
          >
            <div className="card p-8 w-full max-w-md">
              {/* Header */}
              <div className="text-center mb-8">
                <motion.div
                  initial={{ scale: 0.8 }}
                  animate={{ scale: 1 }}
                  transition={{ duration: 0.5, delay: 0.2 }}
                  className="inline-flex items-center gap-2 bg-red-500/10 border border-red-500/20 rounded-full px-4 py-2 mb-4"
                >
                  <Sparkles className="w-4 h-4 text-red-400" />
                  <span className="text-red-400 text-sm font-medium">Admin Access</span>
                </motion.div>

                <h1 className="text-3xl font-bold text-white mb-2">Admin Sign In</h1>
                <p className="text-dark-300">Access your administrative dashboard</p>
                
                {/* Security Warning */}
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                  className="mt-4 p-3 bg-yellow-500/10 border border-yellow-500/20 rounded-lg"
                >
                  <div className="flex items-center justify-center gap-2 text-yellow-400 text-sm">
                    <AlertTriangle className="w-4 h-4" />
                    <span>No default credentials - Create your own admin account</span>
                  </div>
                </motion.div>
                
                {/* Server Status Indicator */}
                <div className="mt-4 flex items-center justify-center gap-2">
                  {serverStatus === 'checking' && (
                    <div className="flex items-center gap-2 text-yellow-400">
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      <span className="text-sm">Checking server...</span>
                    </div>
                  )}
                  {serverStatus === 'online' && (
                    <div className="flex items-center gap-2 text-green-400">
                      <Wifi className="w-4 h-4" />
                      <span className="text-sm">Server Online</span>
                    </div>
                  )}
                  {serverStatus === 'offline' && (
                    <div className="flex items-center gap-2 text-red-400">
                      <WifiOff className="w-4 h-4" />
                      <span className="text-sm">Server Offline</span>
                      <button
                        onClick={handleRetryConnection}
                        className="text-xs bg-red-500/20 hover:bg-red-500/30 px-2 py-1 rounded transition-colors"
                      >
                        Retry
                      </button>
                    </div>
                  )}
                </div>
              </div>

              {/* Form */}
              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Email Field */}
                <div>
                  <label htmlFor="email" className="block text-sm font-medium text-dark-200 mb-2">
                    Admin Email
                  </label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-dark-400" />
                    <input
                      type="email"
                      id="email"
                      name="email"
                      value={formData.email}
                      onChange={handleChange}
                      className="input-field pl-10 w-full"
                      placeholder="Enter your admin email"
                      autoComplete="email"
                      required
                    />
                  </div>
                </div>

                {/* Password Field */}
                <div>
                  <label htmlFor="password" className="block text-sm font-medium text-dark-200 mb-2">
                    Admin Password
                  </label>
                  <div className="relative">
                    <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-dark-400" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      id="password"
                      name="password"
                      value={formData.password}
                      onChange={handleChange}
                      className="input-field pl-10 pr-10 w-full"
                      placeholder="Enter your admin password"
                      autoComplete="current-password"
                      required
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-dark-400 hover:text-white transition-colors"
                    >
                      {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                    </button>
                  </div>
                </div>

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full btn-primary py-3 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isLoading ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                      Signing In...
                    </>
                  ) : (
                    <>
                      Access Admin Panel
                      <ArrowRight className="w-5 h-5" />
                    </>
                  )}
                </button>

                {/* Links */}
                <div className="text-center space-y-3">
                  <p className="text-dark-300">
                    Need admin access?{' '}
                    <Link to="/admin/signup" className="text-red-400 hover:text-red-300 font-medium">
                      Create Admin Account
                    </Link>
                  </p>
                  <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3">
                    <p className="text-red-400 text-sm">
                      <AlertTriangle className="w-4 h-4 inline mr-2" />
                      This is an admin-only area. Regular users should not access this page.
                    </p>
                  </div>
                </div>
              </form>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export default AdminLogin;
