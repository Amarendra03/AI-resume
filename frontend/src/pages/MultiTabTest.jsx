import React, { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Users, Plus, RefreshCw, Eye } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const MultiTabTest = () => {
  const { user, sessionId, isAuthenticated } = useAuth();
  const [sessionInfo, setSessionInfo] = useState({});

  const updateSessionInfo = useCallback(() => {
    setSessionInfo({
      sessionId: sessionId || 'N/A',
      isAuthenticated: isAuthenticated,
      user: user,
      timestamp: new Date().toLocaleTimeString()
    });
  }, [sessionId, user, isAuthenticated]);

  useEffect(() => {
    updateSessionInfo();
    
    // Update every 2 seconds
    const interval = setInterval(updateSessionInfo, 2000);
    return () => clearInterval(interval);
  }, [updateSessionInfo]);

  const openNewTab = () => {
    window.open('/login', '_blank');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-2xl shadow-xl p-8"
        >
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center space-x-3">
              <Users className="w-8 h-8 text-blue-600" />
              <h1 className="text-3xl font-bold text-gray-900">
                Multi-Tab Session Manager
              </h1>
            </div>
            <div className="flex space-x-3">
              <button
                onClick={openNewTab}
                className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
              >
                <Plus className="w-4 h-4" />
                <span>Open New Tab</span>
              </button>
              <button
                onClick={updateSessionInfo}
                className="flex items-center space-x-2 bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700 transition-colors"
              >
                <RefreshCw className="w-4 h-4" />
                <span>Refresh</span>
              </button>
            </div>
          </div>

          {/* Current Tab Info */}
          <div className="bg-blue-50 rounded-lg p-6 mb-8">
            <h2 className="text-xl font-semibold text-blue-900 mb-4 flex items-center">
              <Eye className="w-5 h-5 mr-2" />
              Current Session Information
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">User:</p>
                <p className="font-mono text-sm bg-white p-2 rounded border">
                  {user?.email || 'N/A'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Authenticated:</p>
                <p className={`font-semibold ${isAuthenticated ? 'text-green-600' : 'text-red-600'}`}>
                  {isAuthenticated ? 'Yes' : 'No'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Session ID:</p>
                <p className="font-mono text-sm bg-white p-2 rounded border">
                  {sessionId ? `${sessionId.substring(0, 12)}...` : 'N/A'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Last Updated:</p>
                <p className="font-semibold text-blue-600">
                  {sessionInfo.timestamp || 'N/A'}
                </p>
              </div>
            </div>
          </div>

          {/* Active Sessions */}
          <div className="bg-gray-50 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Session Details
            </h2>
            
            <div className="text-center py-8">
              <Users className="w-12 h-12 mx-auto mb-4 text-blue-500" />
              <p className="text-gray-700 mb-2">Current session is active</p>
              <p className="text-sm text-gray-500">Each browser tab has its own isolated session</p>
            </div>
          </div>

          {/* Instructions */}
          <div className="mt-8 bg-yellow-50 border border-yellow-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-yellow-800 mb-3">
              How to Test Multiple Account Login:
            </h3>
            <ol className="list-decimal list-inside space-y-2 text-yellow-700">
              <li>Click "Open New Tab" to open a new browser tab</li>
              <li>Login with a different account in the new tab</li>
              <li>Each tab maintains its own session independently using sessionStorage</li>
              <li>You can have multiple accounts logged in different tabs</li>
              <li>Sessions are automatically cleared when tab is closed</li>
            </ol>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default MultiTabTest;
