import React, { useEffect, useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import adminService from '../services/adminService';

const ProtectedAdminRoute = ({ children }) => {
  const location = useLocation();
  const [isAuthenticated, setIsAuthenticated] = useState(null); // null = checking, true = authenticated, false = not authenticated
  const [isLoading, setIsLoading] = useState(true);
  
  // Allow access to admin login and signup pages (for authentication)
  const isAuthPage = location.pathname === '/admin/login' || location.pathname === '/admin/signup';
  
  useEffect(() => {
    const checkAuth = async () => {
      if (isAuthPage) {
        setIsAuthenticated(true);
        setIsLoading(false);
        return;
      }
      
      try {
        // Check if admin is logged in using the service
        const isLoggedIn = adminService.isLoggedIn();
        if (isLoggedIn) {
          // Verify token with server
          const verification = await adminService.verifyToken();
          setIsAuthenticated(verification.valid);
        } else {
          setIsAuthenticated(false);
        }
      } catch (error) {
        console.error('Auth check error:', error);
        setIsAuthenticated(false);
      } finally {
        setIsLoading(false);
      }
    };
    
    checkAuth();
  }, [isAuthPage]);
  
  // Show loading while checking authentication
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-red-400 mx-auto mb-4"></div>
          <p className="text-dark-300">Verifying admin access...</p>
        </div>
      </div>
    );
  }
  
  if (isAuthPage) {
    // Allow access to login/signup pages
    return children;
  }
  
  if (!isAuthenticated) {
    // Redirect to admin login if not authenticated
    console.log('🚫 Unauthorized admin access - redirecting to admin login');
    return <Navigate to="/admin/login" replace />;
  }
  
  return children;
};

export default ProtectedAdminRoute;
