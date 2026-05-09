import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle, XCircle, Loader, Mail, RefreshCw, Shield } from 'lucide-react';
import api from '../api/axios';
import toast from 'react-hot-toast';
import { renderError } from '../utils/errorUtils';

const VerifyEmail = () => {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [isVerifying, setIsVerifying] = useState(false);
  const [verificationStatus, setVerificationStatus] = useState(null); // 'success', 'error', null
  const [message, setMessage] = useState('');
  const [isResending, setIsResending] = useState(false);
  const [userEmail, setUserEmail] = useState('');
  const [otp, setOtp] = useState('');

  useEffect(() => {
    // Get email from URL params or location state
    const emailParam = searchParams.get('email') || location.state?.email || '';
    setUserEmail(emailParam);
    
    if (!emailParam) {
      setMessage('Please enter your email address to verify.');
    }
  }, [searchParams, location]);

  const verifyOtp = async () => {
    if (!otp || otp.length !== 6) {
      toast.error('Please enter a valid 6-digit OTP code.');
      return;
    }

    if (!userEmail) {
      toast.error('Please enter your email address.');
      return;
    }

    setIsVerifying(true);
    try {
      console.log('🔐 Verifying OTP for:', userEmail);
      
      const formData = new FormData();
      formData.append('email', userEmail);
      formData.append('otp', otp);

      const response = await api.post('/auth/user/verify-email', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.status === 200) {
        console.log('✅ Email verification successful!');
        setVerificationStatus('success');
        setMessage('Email verified successfully! You can now login.');
        toast.success('Email verified successfully!');
        
        // Redirect to login after 3 seconds
        setTimeout(() => {
          navigate('/login');
        }, 3000);
      }
    } catch (error) {
      console.error('❌ Email verification failed:', error);
      setVerificationStatus('error');
      const errorMessage = error.response?.data?.detail || 'Invalid or expired OTP code.';
      setMessage(errorMessage);
      toast.error(renderError(errorMessage));
    } finally {
      setIsVerifying(false);
    }
  };

  const resendVerification = async () => {
    if (!userEmail) {
      toast.error('Please enter your email address.');
      return;
    }

    setIsResending(true);
    try {
      console.log('🔄 Resending verification OTP to:', userEmail);
      
      const response = await api.post('/auth/user/resend-verification', {
        email: userEmail
      });

      if (response.status === 200) {
        toast.success('Verification OTP sent successfully! Please check your email.');
        setMessage('New verification OTP sent! Please check your inbox and enter the code.');
        setVerificationStatus(null);
      }
    } catch (error) {
      console.error('❌ Resend verification failed:', error);
      const errorMessage = error.response?.data?.detail || 'Failed to resend verification OTP.';
      toast.error(renderError(errorMessage));
      setMessage(renderError(errorMessage));
    } finally {
      setIsResending(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center p-4">
      {/* Background Elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-20 left-10 w-32 h-32 bg-primary-500/10 rounded-full blur-3xl animate-float"></div>
        <div className="absolute bottom-20 right-10 w-40 h-40 bg-secondary-500/10 rounded-full blur-3xl animate-float" style={{ animationDelay: '2s' }}></div>
      </div>

      <div className="relative z-10 w-full max-w-md">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="card p-8 text-center"
        >
          {/* Header */}
          <div className="mb-8">
            <motion.div
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className="inline-flex items-center gap-2 bg-primary-500/10 border border-primary-500/20 rounded-full px-4 py-2 mb-4"
            >
              <Mail className="w-4 h-4 text-primary-400" />
              <span className="text-primary-400 text-sm font-medium">Email Verification</span>
            </motion.div>

            <h1 className="text-3xl font-bold text-white mb-2">Verify Your Email</h1>
            <p className="text-dark-300">Enter the 6-digit OTP sent to your email</p>
          </div>

          {/* Verification Status */}
          <div className="space-y-6">
            {/* OTP Input Form */}
            {!verificationStatus && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="space-y-4"
              >
                {/* Email Input */}
                <div>
                  <label className="block text-sm font-medium text-dark-300 mb-2">
                    Email Address
                  </label>
                  <input
                    type="email"
                    value={userEmail}
                    onChange={(e) => setUserEmail(e.target.value)}
                    placeholder="your@email.com"
                    className="w-full px-4 py-3 bg-dark-700/50 border border-dark-600 rounded-lg text-white focus:outline-none focus:border-primary-500 transition-all"
                  />
                </div>

                {/* OTP Input */}
                <div>
                  <label className="block text-sm font-medium text-dark-300 mb-2">
                    Verification Code
                  </label>
                  <input
                    type="text"
                    value={otp}
                    onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                    placeholder="000000"
                    maxLength={6}
                    className="w-full px-4 py-3 bg-dark-700/50 border border-dark-600 rounded-lg text-white text-center text-2xl tracking-widest focus:outline-none focus:border-primary-500 transition-all"
                    style={{ letterSpacing: '0.5em' }}
                  />
                  <p className="text-xs text-dark-400 mt-2 text-center">
                    Enter the 6-digit code sent to your email
                  </p>
                </div>

                {/* Verify Button */}
                <button
                  onClick={verifyOtp}
                  disabled={isVerifying || otp.length !== 6 || !userEmail}
                  className="w-full btn-primary py-3 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isVerifying ? (
                    <>
                      <Loader className="w-5 h-5 animate-spin" />
                      Verifying...
                    </>
                  ) : (
                    <>
                      <Shield className="w-5 h-5" />
                      Verify Email
                    </>
                  )}
                </button>

                {/* Resend OTP */}
                <div className="text-center">
                  <button
                    onClick={resendVerification}
                    disabled={isResending || !userEmail}
                    className="text-sm text-primary-400 hover:text-primary-300 underline disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isResending ? 'Sending...' : 'Didn\'t receive the code? Resend OTP'}
                  </button>
                  <p className="text-xs text-dark-400 mt-2">
                    OTP expires in 15 minutes
                  </p>
                </div>

                {message && (
                  <p className="text-yellow-400 text-sm text-center">{message}</p>
                )}
              </motion.div>
            )}

            {verificationStatus === 'success' && (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.5 }}
                className="flex flex-col items-center space-y-4"
              >
                <CheckCircle className="w-16 h-16 text-green-400" />
                <h2 className="text-xl font-semibold text-white">Email Verified!</h2>
                <p className="text-dark-300">{message}</p>
                <p className="text-sm text-dark-400">Redirecting to login page...</p>
              </motion.div>
            )}

            {verificationStatus === 'error' && (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.5 }}
                className="flex flex-col items-center space-y-4"
              >
                <XCircle className="w-16 h-16 text-red-400" />
                <h2 className="text-xl font-semibold text-white">Verification Failed</h2>
                <p className="text-dark-300 text-center">{renderError(message)}</p>
                
                <div className="flex gap-3">
                  <button
                    onClick={() => {
                      setVerificationStatus(null);
                      setOtp('');
                    }}
                    className="btn-secondary px-6 py-2"
                  >
                    Try Again
                  </button>
                  <button
                    onClick={() => navigate('/login')}
                    className="btn-primary px-6 py-2"
                  >
                    Go to Login
                  </button>
                </div>
              </motion.div>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default VerifyEmail;
