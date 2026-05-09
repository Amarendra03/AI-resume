import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider } from './context/AuthContext';
import { ContentProvider } from './context/ContentContext';
import ProtectedRoute from './components/ProtectedRoute';
import PublicRoute from './components/PublicRoute';
import Home from './pages/Home';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import Reports from './pages/Reports';
import AdminLogin from './pages/AdminLogin';
import AdminSignup from './pages/AdminSignup';
import AdminDashboard from './pages/AdminDashboard';
import AIResumeInterview from './pages/AIResumeInterview';
import ResumeAnalysisResults from './pages/ResumeAnalysisResults';
import InterviewEntry from './pages/InterviewEntry';
import InterviewReport from './pages/InterviewReport';
import VerifyEmail from './pages/VerifyEmail';
import MultiTabTest from './pages/MultiTabTest';
import ProtectedAdminRoute from './components/ProtectedAdminRoute';
import AdminAccess from './components/AdminAccess';

function App() {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <ContentProvider>
          <div className="App">
            <Toaster
              position="top-right"
              toastOptions={{
                duration: 4000,
                style: {
                  background: '#1e293b',
                  color: '#fff',
                  border: '1px solid #475569',
                },
                success: {
                  iconTheme: {
                    primary: '#22c55e',
                    secondary: '#fff',
                  },
                },
                error: {
                  iconTheme: {
                    primary: '#ef4444',
                    secondary: '#fff',
                  },
                },
              }}
            />
            <Routes>
              {/* Public Routes */}
              <Route path="/" element={<Home />} />
              <Route path="/verify-email" element={<VerifyEmail />} />
              
              {/* Auth Routes - Redirect to dashboard if already logged in */}
              <Route path="/login" element={
                <PublicRoute>
                  <Login />
                </PublicRoute>
              } />
              <Route path="/signup" element={
                <PublicRoute>
                  <Signup />
                </PublicRoute>
              } />
              
              {/* Protected User Routes */}
              <Route path="/dashboard" element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              } />
              <Route path="/reports" element={
                <ProtectedRoute>
                  <Reports />
                </ProtectedRoute>
              } />
              <Route path="/resume" element={
                <ProtectedRoute>
                  <AIResumeInterview />
                </ProtectedRoute>
              } />
              <Route path="/interview-entry" element={
                <ProtectedRoute>
                  <InterviewEntry />
                </ProtectedRoute>
              } />
              <Route path="/ai-interview" element={
                <ProtectedRoute>
                  <AIResumeInterview />
                </ProtectedRoute>
              } />
              <Route path="/resume-analysis" element={
                <ProtectedRoute>
                  <ResumeAnalysisResults />
                </ProtectedRoute>
              } />
              <Route path="/interview/:interviewId/report" element={
                <ProtectedRoute>
                  <InterviewReport />
                </ProtectedRoute>
              } />
              <Route path="/multi-tab-test" element={
                <ProtectedRoute>
                  <MultiTabTest />
                </ProtectedRoute>
              } />
              
              {/* Admin Routes - PROTECTED */}
              <Route path="/admin/login" element={
                <ProtectedAdminRoute>
                  <AdminLogin />
                </ProtectedAdminRoute>
              } />
              <Route path="/admin/signup" element={
                <ProtectedAdminRoute>
                  <AdminSignup />
                </ProtectedAdminRoute>
              } />
              <Route path="/admin/dashboard" element={
                <ProtectedAdminRoute>
                  <AdminDashboard />
                </ProtectedAdminRoute>
              } />
              
              {/* Hidden Admin Access */}
              <Route path="/admin-access" element={<AdminAccess />} />
            </Routes>
          </div>
        </ContentProvider>
      </AuthProvider>
    </Router>
  );
}

export default App;
