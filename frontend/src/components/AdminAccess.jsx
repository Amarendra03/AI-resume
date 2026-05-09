import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Shield, Lock, Eye, EyeOff, CheckCircle } from 'lucide-react';
import { Link } from 'react-router-dom';

const AdminAccess = () => {
  const [showAccess, setShowAccess] = useState(false);
  const [accessCode, setAccessCode] = useState('');
  const [isValidCode, setIsValidCode] = useState(false);

  // Secret access code - change this to something secure
  const SECRET_ADMIN_CODE = 'ADMIN2024';

  const handleAccessCodeSubmit = (e) => {
    e.preventDefault();
    if (accessCode === SECRET_ADMIN_CODE) {
      setIsValidCode(true);
      setShowAccess(true);
    } else {
      alert('Invalid access code');
    }
  };

  // Hidden trigger - only show if user knows the secret
  if (!showAccess) {
    return (
      <div className="fixed bottom-4 right-4 z-50">
        <button
          onClick={() => setShowAccess(true)}
          className="bg-transparent text-transparent hover:bg-transparent hover:text-transparent w-1 h-1 opacity-0"
          title="Hidden admin access"
        >
          Admin Access
        </button>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-dark-800 p-8 rounded-lg shadow-2xl max-w-md w-full mx-4"
      >
        <div className="text-center mb-6">
          <Shield className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-white mb-2">Admin Access</h2>
          <p className="text-dark-300">Enter the admin access code to continue</p>
        </div>

        {!isValidCode ? (
          <form onSubmit={handleAccessCodeSubmit} className="space-y-4">
            <div>
              <label className="block text-dark-200 text-sm font-medium mb-2">
                Access Code
              </label>
              <input
                type="password"
                value={accessCode}
                onChange={(e) => setAccessCode(e.target.value)}
                className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white focus:border-primary-500 focus:outline-none"
                placeholder="Enter admin access code"
                required
              />
            </div>
            <button
              type="submit"
              className="w-full bg-red-600 hover:bg-red-700 text-white py-3 rounded-lg font-medium transition-colors"
            >
              Verify Access
            </button>
          </form>
        ) : (
          <div className="space-y-4">
            <div className="text-center">
              <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
              <p className="text-green-400 font-medium">Access Granted</p>
            </div>
            <div className="space-y-2">
              <Link
                to="/admin/login"
                className="block w-full bg-primary-600 hover:bg-primary-700 text-white py-3 rounded-lg font-medium transition-colors text-center"
                onClick={() => {
                  setShowAccess(false);
                  setAccessCode('');
                  setIsValidCode(false);
                }}
              >
                Admin Login
              </Link>
              <Link
                to="/admin/signup"
                className="block w-full bg-secondary-600 hover:bg-secondary-700 text-white py-3 rounded-lg font-medium transition-colors text-center"
                onClick={() => {
                  setShowAccess(false);
                  setAccessCode('');
                  setIsValidCode(false);
                }}
              >
                Admin Signup
              </Link>
            </div>
          </div>
        )}

        <button
          onClick={() => {
            setShowAccess(false);
            setAccessCode('');
            setIsValidCode(false);
          }}
          className="w-full mt-4 text-dark-400 hover:text-white transition-colors"
        >
          Close
        </button>
      </motion.div>
    </div>
  );
};

export default AdminAccess;
