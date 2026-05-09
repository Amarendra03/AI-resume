// Dashboard component with JWT authentication and database-only score fetching
import React, { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { 
  Brain, Camera, Trophy, TrendingUp, Target, Calendar, Award, Star, Play, Upload,
  BarChart3, Settings, LogOut, Bell, ArrowRight, CheckCircle, Zap, X, User, Shield, HelpCircle,
  Eye, EyeOff, Lightbulb, TrendingDown, AlertTriangle, CheckCircle2, Clock,
  Activity, PieChart, LineChart, BarChart, Smartphone, Monitor, Globe, Database, FileText
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../api/axios';
import toast from 'react-hot-toast';
import { renderError } from '../utils/errorUtils';
import { useAuth } from '../context/AuthContext';
import TrendsAnalysis from '../components/TrendsAnalysis';

const Dashboard = () => {
  const navigate = useNavigate();
  const { user: authUser, logout, updateUser, sessionId } = useAuth();
  const [stats, setStats] = useState([]);
  const [recentActivities, setRecentActivities] = useState([]);
  const [upcomingSessions, setUpcomingSessions] = useState([]);
  const [quickActions, setQuickActions] = useState([]);
  const [progressData, setProgressData] = useState([]);
  const [realProgressData, setRealProgressData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({
    full_name: '',
    email: '',
    username: '',
    phone_number: '',
    location: '',
    bio: '',
    current_role: '',
    company: '',
    years_of_experience: ''
  });
  const [activeTab, setActiveTab] = useState('profile'); // Default to profile tab
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [isChangingPassword, setIsChangingPassword] = useState(false);
  const [passwordSuccessMessage, setPasswordSuccessMessage] = useState('');
  const [showPasswords, setShowPasswords] = useState({
    current: false,
    new: false,
    confirm: false
  });
  const [passwordForm, setPasswordForm] = useState({
    current_password: '',
    new_password: '',
    confirm_password: ''
  });

  // AI Analytics State
  const [aiInsights, setAiInsights] = useState({
    recommendations: [],
    performanceTrends: [],
    skillGaps: [],
    nextSteps: [],
    aiScore: 0,
    confidenceLevel: 'low',
    improvementAreas: []
  });
  const [aiLoading, setAiLoading] = useState(false);
  
  // Resume Score State
  const [resumeScoreValue, setResumeScoreValue] = useState("0%");

  const getAuthHeader = useCallback(() => {
    const token = sessionStorage.getItem('token') || localStorage.getItem('token');
    return token ? { Authorization: `Bearer ${token}` } : {};
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const handleStartInterview = async (e) => {
    e.preventDefault();
    try {
      // Just navigate to interview entry page
      // That page will check eligibility and show results
      navigate('/interview-entry');
    } catch (error) {
      console.error('Error navigating to interview entry:', error);
      toast.error('Failed to navigate to interview. Please try again.');
    }
  };

  const handleSettingsClick = () => {
    setShowSettings(true);
    // Populate form with current user data
    if (authUser) {
      setEditForm({
        full_name: authUser.full_name || '',
        email: authUser.email || '',
        username: authUser.username || '',
        phone_number: authUser.phone_number || '',
        location: authUser.location || '',
        bio: authUser.bio || '',
        current_role: authUser.current_role || '',
        company: authUser.company || '',
        years_of_experience: authUser.years_of_experience || ''
      });
    }
  };

  const handleEditClick = () => {
    setIsEditing(true);
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    // Reset form to current values
    if (authUser) {
      setEditForm({
        full_name: authUser.full_name || '',
        email: authUser.email || '',
        username: authUser.username || '',
        phone_number: authUser.phone_number || '',
        location: authUser.location || '',
        bio: authUser.bio || '',
        current_role: authUser.current_role || '',
        company: authUser.company || '',
        years_of_experience: authUser.years_of_experience || ''
      });
    }
  };

  const handleSaveProfile = async () => {
    try {
      if (!sessionId) {
        toast.error('Please login again');
        return;
      }

      const response = await api.put('/users/profile', editForm, {
        headers: getAuthHeader()
      });

      if (response.status === 200) {
        // Update auth context with new user data
        updateUser(response.data);
        
        toast.success('Profile updated successfully!');
        setIsEditing(false);
      }
    } catch (error) {
      console.error('Error updating profile:', error);
      toast.error('Failed to update profile. Please try again.');
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setEditForm(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleModalClose = () => {
    setShowSettings(false);
    setIsEditing(false);
    setActiveTab('profile');
  };

  const handlePasswordModalClose = () => {
    setShowPasswordModal(false);
    setPasswordForm({
      current_password: '',
      new_password: '',
      confirm_password: ''
    });
    setIsChangingPassword(false);
    setPasswordSuccessMessage('');
    setShowPasswords({
      current: false,
      new: false,
      confirm: false
    });
  };

  const handleOpenPasswordModal = () => {
    setShowPasswordModal(true);
    setPasswordForm({
      current_password: '',
      new_password: '',
      confirm_password: ''
    });
    setIsChangingPassword(false);
    setPasswordSuccessMessage('');
    setShowPasswords({
      current: false,
      new: false,
      confirm: false
    });
  };

  const handleClickOutside = (e) => {
    if (e.target === e.currentTarget) {
      handleModalClose();
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    
    // Validate current password
    if (!passwordForm.current_password.trim()) {
      toast.error('Current password is required');
      return;
    }

    // Validate new password
    if (!passwordForm.new_password.trim()) {
      toast.error('New password is required');
      return;
    }

    if (passwordForm.new_password.length < 6) {
      toast.error('New password must be at least 6 characters long');
      return;
    }

    // Additional password strength validation
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/;
    if (!passwordRegex.test(passwordForm.new_password)) {
      toast.error('Password must contain at least one lowercase letter, one uppercase letter, and one number');
      return;
    }

    // Check if new password is different from current
    if (passwordForm.current_password === passwordForm.new_password) {
      toast.error('New password must be different from current password');
      return;
    }

    // Additional security: Check for common weak passwords
    const weakPasswords = ['password', '123456', 'qwerty', 'admin', 'user'];
    if (weakPasswords.includes(passwordForm.new_password.toLowerCase())) {
      toast.error('Please choose a stronger password');
      return;
    }

    // Validate password confirmation
    if (!passwordForm.confirm_password.trim()) {
      toast.error('Please confirm your new password');
      return;
    }

    if (passwordForm.new_password !== passwordForm.confirm_password) {
      toast.error('New passwords do not match');
      return;
    }

    try {
      setIsChangingPassword(true);

      const response = await api.post('/users/change-password', {
        current_password: passwordForm.current_password,
        new_password: passwordForm.new_password,
        confirm_password: passwordForm.confirm_password
      }, {
        headers: getAuthHeader()
      });

      if (response.status === 200) {
        setPasswordSuccessMessage('Password changed successfully!');
        toast.success('Password changed successfully!');
        setTimeout(() => {
          setShowPasswordModal(false);
          setPasswordForm({
            current_password: '',
            new_password: '',
            confirm_password: ''
          });
          setPasswordSuccessMessage('');
        }, 2000);
      }
    } catch (error) {
      console.error('Error changing password:', error);
      
      // Handle specific error cases
      if (error.response?.status === 400) {
        const detail = error.response?.data?.detail;
        toast.error(detail || 'Invalid password data. Please check your inputs.');
      } else if (error.response?.status === 404) {
        toast.error('User not found. Please login again.');
        logout();
      } else if (error.response?.status === 500) {
        toast.error('Server error. Please try again later.');
      } else if (!error.response) {
        toast.error('Network error. Please check your connection.');
      } else {
        toast.error('Failed to change password. Please try again.');
      }
    } finally {
      setIsChangingPassword(false);
    }
  };

  const handlePasswordInputChange = (e) => {
    const { name, value } = e.target;
    setPasswordForm(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const isPasswordFormValid = () => {
    return (
      passwordForm.current_password.trim() &&
      passwordForm.new_password.trim() &&
      passwordForm.confirm_password.trim() &&
      passwordForm.new_password.length >= 6 &&
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(passwordForm.new_password) &&
      passwordForm.new_password === passwordForm.confirm_password &&
      passwordForm.current_password !== passwordForm.new_password
    );
  };

  const togglePasswordVisibility = (field) => {
    setShowPasswords(prev => ({
      ...prev,
      [field]: !prev[field]
    }));
  };

  // All localStorage score functions have been completely removed
  // Dashboard now fetches fresh data from database only via JWT authentication

  // AI Analytics Functions
  const fetchAiInsights = useCallback(async () => {
    try {
      setAiLoading(true);
      if (!sessionId) return;

      const response = await api.get('/ai/insights');

      if (response.status === 200) {
        setAiInsights(response.data);
      }
    } catch (error) {
      setAiInsights(null);
    } finally {
      setAiLoading(false);
    }
  }, [sessionId]);

  const getAiRecommendationIcon = (type) => {
    switch (type) {
      case 'skill': return <Database className="w-4 h-4" />;
      case 'practice': return <Target className="w-4 h-4" />;
      case 'resume': return <FileText className="w-4 h-4" />;
      default: return <Lightbulb className="w-4 h-4" />;
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'text-red-400 bg-red-500/20 border-red-500/30';
      case 'medium': return 'text-yellow-400 bg-yellow-500/20 border-yellow-500/30';
      case 'low': return 'text-green-400 bg-green-500/20 border-green-500/30';
      default: return 'text-blue-400 bg-blue-500/20 border-blue-500/30';
    }
  };

  const getTrendIcon = (trend) => {
    switch (trend) {
      case 'up': return <TrendingUp className="w-4 h-4 text-green-400" />;
      case 'down': return <TrendingDown className="w-4 h-4 text-red-400" />;
      case 'stable': return <Activity className="w-4 h-4 text-blue-400" />;
      default: return <Activity className="w-4 h-4 text-gray-400" />;
    }
  };

  const fetchRealProgressData = useCallback(async () => {
    try {
      if (!sessionId) {
        return;
      }

      const response = await api.get('/users/progress', {
        headers: getAuthHeader()
      });

      if (response.status === 200) {
        setRealProgressData(response.data);
      }
    } catch (error) {
    }
  }, [sessionId]);

  // Define fetchDashboardData function outside useEffect so it can be accessed by event listener
  const fetchDashboardData = useCallback(async () => {
    let data = null;
    try {
      setIsLoading(true);
      setError(null);

      // Try to fetch dashboard data from backend using session
      if (sessionId) {
        try {
          const response = await api.get('/users/dashboard', {
            headers: getAuthHeader()
          });
          
          // Handle nested API response structure
          if (response.data && response.data.status === 'success' && response.data.data) {
            data = response.data.data;
          } else {
            data = response.data;
          }
          
          if (data.recent_activities) {
            setRecentActivities(data.recent_activities.map(activity => ({
              type: activity.type,
              title: activity.title,
              score: activity.score,
              time: new Date(activity.timestamp).toLocaleDateString(),
              status: activity.type === 'interview' ? 'completed' : 'completed'
            })));
          }
          
          if (data.upcoming_interviews) {
            setUpcomingSessions(data.upcoming_interviews.map(interview => ({
              title: `${interview.type} Interview`,
              time: new Date(interview.scheduled_at).toLocaleDateString(),
              type: interview.type
            })));
          }
        } catch (apiError) {
          setError("Failed to load dashboard data from server. Please try again later.");
        }
      }
      
      // Set stats with available data
      let currentResumeScore = "0%";
      
      // Use resume score directly from API - check both fields
      if (data && (data.resume_score || data.stats?.avg_score) && (data.resume_score > 0 || data.stats?.avg_score > 0)) {
        const score = data.resume_score || data.stats?.avg_score;
        currentResumeScore = `${Math.round(score)}%`;
      }
      
      // Update the state with the calculated score
      setResumeScoreValue(currentResumeScore);
      
      // Update AI Insights with the resume score
      if (currentResumeScore !== "0%") {
        const scoreNumber = parseInt(currentResumeScore.replace('%', ''));
        setAiInsights(prev => ({
          ...prev,
          aiScore: scoreNumber,
          confidenceLevel: scoreNumber >= 80 ? 'high' : scoreNumber >= 60 ? 'medium' : 'low'
        }));
      }
      
      // Map backend fields - handle different field names from backend service
      const totalInterviews = data?.stats?.interview_count || data?.stats?.total_resumes || 0;
      const confidenceScore = data?.confidence_score ? Math.round(data.confidence_score) : 0;
      const badgesEarned = data?.stats?.total_points || data?.stats?.improvements || 0;
      
      setStats([
        { title: "Total Interviews", value: totalInterviews, icon: <Camera className="w-6 h-6" />, color: "from-secondary-500 to-secondary-600", change: "+0%" },
        { title: "Resume Score", value: currentResumeScore, icon: <Brain className="w-6 h-6" />, color: "from-primary-500 to-primary-600", change: "+0%" },
        { title: "Confidence Level", value: confidenceScore, icon: <TrendingUp className="w-6 h-6" />, color: "from-accent-500 to-accent-600", change: "+0%" },
        { title: "Badges Earned", value: badgesEarned, icon: <Trophy className="w-6 h-6" />, color: "from-warning-500 to-warning-600", change: "+0" }
      ]);
      
      // Always set recent activities with resume analysis if available
      const defaultActivities = [
        { type: "welcome", title: "Welcome to the platform!", score: null, time: "Just now", status: "completed" }
      ];
      
      // Add resume analysis activity if we have a resume score
      if (data && data.resume_score && data.resume_score > 0) {
        defaultActivities.unshift({
          type: "resume",
          title: "Resume Analysis Completed",
          score: `${data.resume_score}%`,
          time: "Just now",
          status: "completed"
        });
      }
      
      setRecentActivities(defaultActivities);
      
      if (upcomingSessions.length === 0) {
        setUpcomingSessions([
          { title: "No upcoming sessions", time: "Schedule your first interview", type: "none" }
        ]);
      }
      
      setQuickActions([
        { title: "Start Interview", icon: <Play className="w-5 h-5" />, color: "from-secondary-500 to-secondary-600", link: "/interview" },
        { title: "Upload Resume", icon: <Upload className="w-5 h-5" />, color: "from-secondary-500 to-secondary-600", link: "/resume" },
        { title: "View Reports", icon: <BarChart3 className="w-5 h-5" />, color: "from-accent-500 to-accent-600", link: "/reports" },
        { title: "Practice Mode", icon: <Target className="w-5 h-5" />, color: "from-warning-500 to-warning-600", link: "/practice" }
      ]);
      
      setProgressData([
        { skill: "Technical Skills", progress: 0, color: "from-primary-500 to-primary-600" },
        { skill: "Communication", progress: 0, color: "from-secondary-500 to-primary-600" },
        { skill: "Problem Solving", progress: 0, color: "from-accent-500 to-accent-600" },
        { skill: "Leadership", progress: 0, color: "from-warning-500 to-warning-600" }
      ]);
      
      // Fetch real progress data
      await fetchRealProgressData();
      
      // Fetch AI insights
      await fetchAiInsights();
      
    } catch (error) {
      console.error("Failed to fetch dashboard data:", error);
      setError("Failed to load dashboard data. Please try again later.");
      
      // Set fallback data on error
      setStats([
        { title: "Total Interviews", value: "0", icon: <Camera className="w-6 h-6" />, color: "from-secondary-500 to-secondary-600", change: "+0%" },
        { title: "Resume Score", value: "0%", icon: <Brain className="w-6 h-6" />, color: "from-primary-500 to-primary-600", change: "+0%" },
        { title: "Confidence Level", value: "0", icon: <TrendingUp className="w-6 h-6" />, color: "from-accent-500 to-accent-600", change: "+0%" },
        { title: "Badges Earned", value: "0", icon: <Trophy className="w-6 h-6" />, color: "from-warning-500 to-warning-600", change: "+2" }
      ]);
      
      setRecentActivities([
        { type: "welcome", title: "Welcome to the platform!", score: null, time: "Just now", status: "completed" }
        ]);
      
      setUpcomingSessions([
        { title: "No upcoming sessions", time: "Schedule your first interview", type: "none" }
      ]);
      
      setQuickActions([
        { title: "Start Interview", icon: <Play className="w-5 h-5" />, color: "from-primary-500 to-primary-600", link: "/ai-interview" },
        { title: "Upload Resume", icon: <Upload className="w-5 h-5" />, color: "from-secondary-500 to-secondary-600", link: "/resume" },
        { title: "View Reports", icon: <BarChart3 className="w-5 h-5" />, color: "from-accent-500 to-accent-600", link: "/reports" },
        { title: "Practice Mode", icon: <Target className="w-5 h-5" />, color: "from-warning-500 to-warning-600", link: "/practice" }
      ]);
      
      setProgressData([
        { skill: "Technical Skills", progress: 0, color: "from-primary-500 to-primary-600" },
        { skill: "Communication", progress: 0, color: "from-secondary-500 to-secondary-600" },
        { skill: "Problem Solving", progress: 0, color: "from-accent-500 to-accent-600" },
        { skill: "Leadership", progress: 0, color: "from-warning-500 to-warning-600" }
      ]);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, fetchAiInsights, fetchRealProgressData]);

  // Initial data load
  useEffect(() => {
    // Check if user is admin - redirect to admin dashboard
    if (authUser?.role === 'admin') {
      navigate('/admin/dashboard', { replace: true });
      return;
    }
    
    // Set profile form if user data available
    if (authUser) {
      setEditForm({
        full_name: authUser.full_name || '',
        email: authUser.email || '',
        username: authUser.username || '',
        phone_number: authUser.phone_number || '',
        location: authUser.location || '',
        bio: authUser.bio || '',
        current_role: authUser.current_role || '',
        company: authUser.company || '',
        years_of_experience: authUser.years_of_experience || ''
      });
    }
    
    // Check URL params for resume analysis completion
    const urlParams = new URLSearchParams(window.location.search);
    const resumeAnalyzed = urlParams.get('resume_analyzed');
    
    if (resumeAnalyzed) {
      setError('✅ Resume analysis completed successfully! Your score has been updated in the dashboard.');
      window.history.replaceState({}, document.title, window.location.pathname);
      
      setTimeout(() => {
        fetchDashboardData();
      }, 500);
    } else {
      fetchDashboardData();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const downloadProgressData = async (format = 'json') => {
    try {
      if (!sessionId) {
        toast.error('Please login again');
        return;
      }

      const response = await api.get(`/users/progress/export?format=${format}`, {
        headers: getAuthHeader()
      });

      if (response.status === 200) {
        const data = response.data;
        
        if (format === 'csv') {
          // Download CSV file
          const blob = new Blob([data.content], { type: 'text/csv' });
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = data.filename || 'progress_report.csv';
          document.body.appendChild(a);
          a.click();
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
          toast.success('Progress data downloaded as CSV!');
        } else {
          // Download JSON file
          const blob = new Blob([JSON.stringify(data.data, null, 2)], { type: 'application/json' });
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = `progress_report_${new Date().toISOString().split('T')[0]}.json`;
          document.body.appendChild(a);
          a.click();
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
          toast.success('Progress data downloaded as JSON!');
        }
      }
    } catch (error) {
      console.error('Error downloading progress data:', error);
      toast.error('Failed to download progress data');
    }
  };

  // Removed duplicate useEffect - consolidated into single initial load above
  // Removed problematic page visibility useEffect that was causing infinite refresh

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900">
      {/* Header */}
      <header className="bg-dark-800/50 backdrop-blur-sm border-b border-dark-700">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          </div>
          <div className="flex items-center gap-4">
            <button 
              onClick={fetchDashboardData}
              disabled={isLoading}
              className="relative p-2 text-dark-300 hover:text-white transition-colors disabled:opacity-50"
              title="Refresh Dashboard"
            >
              {isLoading ? (
                <div className="w-6 h-6 border-2 border-dark-300 border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <Brain className="w-6 h-6" />
              )}
            </button>
            
            <button className="relative p-2 text-dark-300 hover:text-white transition-colors">
              <Bell className="w-6 h-6" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-accent-500 rounded-full"></span>
            </button>

            <button onClick={handleSettingsClick} className="p-2 text-dark-300 hover:text-white transition-colors">
              <Settings className="w-6 h-6" />
            </button>
            <button onClick={handleLogout} className="p-2 text-dark-300 hover:text-white transition-colors">
              <LogOut className="w-6 h-6" />
            </button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }} className="mb-8">
          <h2 className="text-3xl font-bold text-white mb-2">Welcome back, {authUser?.full_name || authUser?.username || 'User'}! 👋</h2>
          <p className="text-dark-300">Ready to continue your interview preparation journey?</p>
        </motion.div>

        {/* Loading State */}
        {isLoading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mb-8">
            <div className="card p-8 text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
              <p className="text-dark-300">Loading your dashboard...</p>
            </div>
          </motion.div>
        )}

        {/* Error Display */}
        {error && !isLoading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mb-8">
            <div className="card p-4 bg-red-500/10 border border-red-500/20">
              <p className="text-red-400 text-center">{renderError(error)}</p>
            </div>
          </motion.div>
        )}

        {/* Stats Grid */}
        {!isLoading && (
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            {stats.map((stat, index) => (
              <motion.div 
                key={index} 
                initial={{ opacity: 0, y: 20 }} 
                animate={{ opacity: 1, y: 0 }} 
                transition={{ duration: 0.5, delay: index * 0.1 }} 
                className={`card p-6 ${stat.title === "Resume Score" ? "relative overflow-hidden" : ""}`}
              >
                {stat.title === "Resume Score" && (
                  <div className="absolute top-0 right-0 w-20 h-20 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-2xl"></div>
                )}
                <div className="flex items-center justify-between mb-4">
                  <div className={`w-12 h-12 rounded-lg bg-gradient-to-r ${stat.color} flex items-center justify-center text-white`}>
                    {stat.icon}
                  </div>
                  <div className="flex items-center gap-2">
                    {stat.title === "Resume Score" && (
                      <div className="flex items-center gap-1">
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                        <span className="text-green-400 text-xs font-medium">Live</span>
                      </div>
                    )}
                    {realProgressData && (
                      <span className="text-accent-400 text-sm font-medium">
                        {index === 0 && realProgressData.overall_progress?.completion_rate > 0 ? `+${Math.round(realProgressData.overall_progress.completion_rate)}%` : stat.change}
                      </span>
                    )}
                  </div>
                </div>
                <h3 className={`font-bold text-white mb-1 ${stat.title === "Resume Score" ? "text-3xl" : "text-2xl"}`}>
                  {stat.value}
                </h3>
                <p className="text-dark-300 text-sm">{stat.title}</p>
                
                {/* Enhanced Resume Score Display */}
                {stat.title === "Resume Score" && (
                  <div className="mt-3">
                    <div className="w-full bg-dark-700 rounded-full h-2 mb-2">
                      <div 
                        className="h-2 rounded-full bg-gradient-to-r from-primary-500 to-secondary-500 transition-all duration-1000 ease-out"
                        style={{ 
                          width: `${parseInt(stat.value) || 0}%` 
                        }}
                      ></div>
                    </div>
                    <div className="flex justify-between text-xs text-dark-400">
                      <span>0%</span>
                      <span>50%</span>
                      <span>100%</span>
                    </div>
                    <div className="flex items-center justify-between mt-2">
                      <div className="text-xs text-primary-400 font-medium">
                        Latest AI Analysis
                      </div>
                      <button
                        onClick={() => {
                          fetchDashboardData();
                        }}
                        className="text-xs text-accent-400 hover:text-accent-300 transition-colors"
                        title="Refresh Resume Score"
                      >
                        🔄 Refresh
                      </button>
                    </div>
                  </div>
                )}
                
                {realProgressData && index === 0 && (
                  <p className="text-xs text-dark-400 mt-1">
                    Completion Rate: {realProgressData.overall_progress?.completion_rate || 0}%
                  </p>
                )}
              </motion.div>
            ))}
          </div>
        )}

        
        <TrendsAnalysis />

      
        {/* <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8, delay: 0.1 }} className="mb-8">
          <div className="card p-6 relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-3xl"></div>
            <div className="relative z-10">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <Brain className="w-6 h-6 text-primary-400" />
                  <h3 className="text-2xl font-bold text-white">AI-Powered Insights</h3>
                </div>
                <button
                  onClick={fetchAiInsights}
                  disabled={aiLoading}
                  className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors flex items-center gap-2"
                >
                  {aiLoading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <Brain className="w-4 h-4" />
                      Refresh AI
                    </>
                  )}
                </button>
              </div>

              {aiLoading ? (
                <div className="text-center py-8">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
                  <p className="text-dark-300">AI is analyzing your performance...</p>
                </div>
              ) : (
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                  
                  <div className="bg-dark-700/50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-3">
                      <Brain className="w-5 h-5 text-primary-400" />
                      <h4 className="text-white font-semibold">AI Score</h4>
                    </div>
                    <div className="text-3xl font-bold text-white mb-2">{aiInsights?.aiScore || resumeScoreValue || "0%"}</div>
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        aiInsights?.confidenceLevel === 'high' ? 'bg-green-500/20 text-green-400' :
                        aiInsights?.confidenceLevel === 'medium' ? 'bg-yellow-500/20 text-yellow-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {aiInsights?.confidenceLevel || 'low'} confidence
                      </span>
                    </div>
                  </div>

                  
                  <div className="bg-dark-700/50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-3">
                      <TrendingUp className="w-5 h-5 text-secondary-400" />
                      <h4 className="text-white font-semibold">Trends</h4>
                    </div>
                    <div className="space-y-2">
                      {aiInsights?.performanceTrends?.slice(0, 2).map((trend, index) => (
                        <div key={index} className="flex items-center justify-between">
                          <span className="text-dark-300 text-sm">{trend.skill}</span>
                          <div className="flex items-center gap-1">
                            {getTrendIcon(trend.trend)}
                            <span className={`text-sm font-medium ${
                              trend.trend === 'up' ? 'text-green-400' :
                              trend.trend === 'down' ? 'text-red-400' :
                              'text-blue-400'
                            }`}>
                              {trend.percentage > 0 ? '+' : ''}{trend.percentage}%
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                 
                  <div className="bg-dark-700/50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-3">
                      <AlertTriangle className="w-5 h-5 text-warning-400" />
                      <h4 className="text-white font-semibold">Skill Gaps</h4>
                    </div>
                    <div className="space-y-2">
                      {aiInsights?.skillGaps?.slice(0, 2).map((gap, index) => (
                        <div key={index} className="flex items-center justify-between">
                          <span className="text-dark-300 text-sm">{gap.skill}</span>
                          <span className={`text-sm font-medium ${
                            gap.priority === 'high' ? 'text-red-400' :
                            gap.priority === 'medium' ? 'text-yellow-400' :
                            'text-green-400'
                          }`}>
                            {gap.gap}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                                    
                   <div className="bg-dark-700/50 p-4 rounded-lg">
                     <div className="flex items-center gap-2 mb-3">
                       <Target className="w-5 h-5 text-accent-400" />
                       <h4 className="text-white font-semibold">Next Steps</h4>
                     </div>
                    <div className="space-y-2">
                      {aiInsights?.nextSteps?.slice(0, 2).map((step, index) => (
                        <div key={index} className="flex items-start gap-2">
                          <CheckCircle2 className="w-3 h-3 text-accent-400 mt-0.5 flex-shrink-0" />
                          <span className="text-dark-300 text-xs leading-relaxed">{step}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </motion.div> */}

        {/* Quick Actions & Skill Progress */}
        <div className="grid lg:grid-cols-3 gap-8">
          <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.8 }} className="lg:col-span-1">
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-white mb-4">Quick Actions</h3>
              <div className="space-y-3">
                {quickActions.map((action, index) => {
                  // Start Interview button with eligibility check
                  if (action.title === "Start Interview") {
                    return (
                      <motion.button
                        key={index}
                        onClick={handleStartInterview}
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className={`w-full p-4 rounded-lg bg-gradient-to-r ${action.color} text-white flex items-center justify-between group hover:shadow-lg transition-all duration-200`}
                      >
                        <div className="flex items-center gap-3">{action.icon}<span className="font-medium">{action.title}</span></div>
                        <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                      </motion.button>
                    );
                  }
                  // Other buttons with regular Link
                  return (
                    <Link key={index} to={action.link}>
                      <motion.button whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }} className={`w-full p-4 rounded-lg bg-gradient-to-r ${action.color} text-white flex items-center justify-between group hover:shadow-lg transition-all duration-200`}>
                        <div className="flex items-center gap-3">{action.icon}<span className="font-medium">{action.title}</span></div>
                        <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                      </motion.button>
                    </Link>
                  );
                })}
              </div>
            </div>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8, delay: 0.2 }} className="lg:col-span-2">
            <div className="card p-6">
               <div className="flex items-center justify-between mb-6">
                 <h3 className="text-xl font-semibold text-white">Skill Progress</h3>
                 {realProgressData && (
                   <div className="flex gap-2">
                     <button
                       onClick={() => downloadProgressData('json')}
                       className="px-3 py-1 text-xs bg-primary-500 text-white rounded hover:bg-primary-600 transition-colors"
                     >
                       Export JSON
                     </button>
                     <button
                       onClick={() => downloadProgressData('csv')}
                       className="px-3 py-1 text-xs bg-secondary-500 text-white rounded hover:bg-secondary-600 transition-colors"
                     >
                       Export CSV
                     </button>
                   </div>
                 )}
               </div>
               
               {realProgressData && realProgressData.skill_progress ? (
                 <div className="space-y-6">
                   {realProgressData.skill_progress.map((item, index) => (
                     <div key={index}>
                       <div className="flex items-center justify-between mb-2">
                         <span className="text-dark-200 font-medium">{item.skill}</span>
                         <div className="flex items-center gap-2">
                           <span className="text-white font-semibold">{item.progress}%</span>
                           <span className="text-xs text-dark-400">({item.interviews_count} interviews)</span>
                         </div>
                       </div>
                       <div className="w-full bg-dark-700 rounded-full h-3">
                         <div 
                           className="h-3 rounded-full bg-gradient-to-r from-primary-500 to-secondary-500 transition-all duration-1000" 
                           style={{ width: `${item.progress}%` }}
                         ></div>
                       </div>
                       {item.last_assessed && (
                         <p className="text-xs text-dark-400 mt-1">
                           Last assessed: {new Date(item.last_assessed).toLocaleDateString()}
                         </p>
                       )}
                     </div>
                   ))}
                 </div>
               ) : (
              <div className="space-y-6">
                {progressData.map((item, index) => (
                  <div key={index}>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-dark-200 font-medium">{item.skill}</span>
                      <span className="text-white font-semibold">{item.progress}%</span>
                    </div>
                    <div className="w-full bg-dark-700 rounded-full h-3">
                      <div className={`h-3 rounded-full bg-gradient-to-r ${item.color} transition-all duration-1000`} style={{ width: `${item.progress}%` }}></div>
                    </div>
                  </div>
                ))}
              </div>
               )}
            </div>
          </motion.div>
        </div>

        {/* Recent Activities & Upcoming Sessions */}
        <div className="grid lg:grid-cols-2 gap-8 mt-8">
          <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.8, delay: 0.3 }}>
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-white mb-6">Recent Activities</h3>
              <div className="space-y-4">
                {recentActivities.map((activity, index) => (
                  <div key={index} className="flex items-center gap-4 p-3 rounded-lg bg-dark-700/50">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-r from-primary-500 to-secondary-500 flex items-center justify-center">
                      {activity.type === 'interview' && <Camera className="w-5 h-5 text-white" />}
                      {activity.type === 'resume' && <Brain className="w-5 h-5 text-white" />}
                      {activity.type === 'practice' && <Target className="w-5 h-5 text-white" />}
                      {activity.type === 'badge' && <Award className="w-5 h-5 text-white" />}
                    </div>
                    <div className="flex-1">
                      <h4 className="text-white font-medium">{activity.title}</h4>
                      <p className="text-dark-400 text-sm">{activity.time}</p>
                    </div>
                    {activity.score && <div className="text-right"><span className="text-accent-400 font-semibold">{activity.score}%</span></div>}
                    {activity.status === 'completed' && <CheckCircle className="w-5 h-5 text-accent-400" />}
                    {activity.status === 'earned' && <Star className="w-5 h-5 text-warning-400" />}
                  </div>
                ))}
              </div>
            </div>
          </motion.div>

          <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.8, delay: 0.4 }}>
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-white mb-6">Upcoming Sessions</h3>
              <div className="space-y-4">
                {upcomingSessions.map((session, index) => (
                  <div key={index} className="flex items-center gap-4 p-3 rounded-lg bg-dark-700/50">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-r from-secondary-500 to-accent-500 flex items-center justify-center">
                      <Calendar className="w-5 h-5 text-white" />
                    </div>
                    <div className="flex-1">
                      <h4 className="text-white font-medium">{session.title}</h4>
                      <p className="text-dark-400 text-sm">{session.time}</p>
                    </div>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      session.type === 'technical' ? 'bg-primary-500/20 text-primary-400' :
                      session.type === 'behavioral' ? 'bg-secondary-500/20 text-secondary-400' :
                      'bg-accent-500/20 text-accent-400'
                    }`}>{session.type}</span>
                  </div>
                ))}
              </div>
              <div className="mt-6">
                <Link to="/schedule">
                  <button className="btn-outline w-full py-3 flex items-center justify-center gap-2">
                    <ArrowRight className="w-5 h-5" />
                    Schedule New Session
                  </button>
                </Link>
              </div>
            </div>
          </motion.div>
        </div>

                 {/* Progress Insights Section */}
         {realProgressData && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8, delay: 0.5 }} className="mt-8">
             <div className="card p-8 relative overflow-hidden">
               <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-3xl"></div>
               <div className="relative z-10">
                 <div className="flex items-center gap-3 mb-6">
                   <BarChart3 className="w-6 h-6 text-accent-400" />
                   <h3 className="text-2xl font-bold text-white">Progress Insights</h3>
                 </div>
                 
                 <div className="grid md:grid-cols-2 gap-6 mb-6">
                   {/* Overall Progress */}
                   <div className="bg-dark-700/50 p-4 rounded-lg">
                     <h4 className="text-lg font-semibold text-white mb-3">Overall Progress</h4>
                     <div className="space-y-2">
                       <div className="flex justify-between">
                         <span className="text-dark-300">Overall Score:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.overall_progress?.overall_progress_percentage || 0}%
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Interviews Completed:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.overall_progress?.completed_interviews || 0}
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Average Score:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.overall_progress?.average_interview_score || 0}/10
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Resume Improvement:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.overall_progress?.resume_improvement || 0}%
                         </span>
                       </div>
                     </div>
                   </div>
                   
                   {/* Trends */}
                   <div className="bg-dark-700/50 p-4 rounded-lg">
                     <h4 className="text-lg font-semibold text-white mb-3">Performance Trends</h4>
                     <div className="space-y-2">
                       <div className="flex justify-between">
                         <span className="text-dark-300">Improvement Rate:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.progress_trends?.improvement_rate || 0}%
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Consistency Score:</span>
                         <span className="text-white font-semibold">
                           {realProgressData.progress_trends?.consistency_score || 0}%
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Confidence Level:</span>
                         <span className="text-white font-semibold capitalize">
                           {realProgressData.overall_progress?.confidence_trend?.confidence_level || 'low'}
                         </span>
                       </div>
                       <div className="flex justify-between">
                         <span className="text-dark-300">Confidence Trend:</span>
                         <span className="text-white font-semibold capitalize">
                           {realProgressData.overall_progress?.confidence_trend?.trend || 'stable'}
                         </span>
                       </div>
                     </div>
                   </div>
                 </div>
                 
                 {/* Recent Achievements */}
                 {realProgressData.recent_achievements && realProgressData.recent_achievements.length > 0 && (
                   <div>
                     <h4 className="text-lg font-semibold text-white mb-3">Recent Achievements</h4>
                     <div className="grid md:grid-cols-2 gap-3">
                       {realProgressData.recent_achievements.slice(0, 4).map((achievement, index) => (
                         <div key={index} className="bg-dark-700/50 p-3 rounded-lg">
                           <div className="flex items-center gap-2 mb-2">
                             <span className="text-2xl">{achievement.icon}</span>
                             <span className="text-white font-medium text-sm">{achievement.title}</span>
                           </div>
                           <p className="text-dark-300 text-xs">{achievement.description}</p>
                           <p className="text-dark-400 text-xs mt-1">
                             {new Date(achievement.date).toLocaleDateString()}
                           </p>
                         </div>
                       ))}
                     </div>
                   </div>
                 )}
               </div>
             </div>
           </motion.div>
         )}
         
         {/* AI Recommendations Section */}
         <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8, delay: 0.5 }} className="mt-8">
           <div className="card p-8 relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-3xl"></div>
             <div className="relative z-10">
               <div className="flex items-center gap-3 mb-6">
                 <Lightbulb className="w-6 h-6 text-accent-400" />
                 <h3 className="text-2xl font-bold text-white">AI Recommendations</h3>
               </div>
               
               <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                 {aiInsights && aiInsights.recommendations && aiInsights.recommendations.length > 0 ? (
                   aiInsights.recommendations.map((rec, index) => (
                     <motion.div 
                       key={index}
                       initial={{ opacity: 0, y: 20 }}
                       animate={{ opacity: 1, y: 0 }}
                       transition={{ duration: 0.5, delay: index * 0.1 }}
                       className="bg-dark-700/50 p-6 rounded-lg border border-dark-600 hover:border-primary-500/30 transition-all duration-300"
                     >
                       <div className="flex items-start justify-between mb-4">
                         <div className="flex items-center gap-3">
                           <div className="w-10 h-10 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
                             {getAiRecommendationIcon(rec.type)}
                           </div>
                           <div>
                             <h4 className="text-white font-semibold">{rec.title}</h4>
                             <span className={`px-2 py-1 rounded-full text-xs font-medium border ${getPriorityColor(rec.priority)}`}>
                               {rec.priority} priority
                             </span>
                           </div>
                         </div>
                       </div>
                       <p className="text-dark-300 text-sm leading-relaxed mb-4">{rec.description}</p>
                       <button className="w-full px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors text-sm">
                         Take Action
                       </button>
                     </motion.div>
                   ))
                 ) : (
                   <div className="col-span-full text-center py-8">
                     <Lightbulb className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                     <p className="text-dark-300 text-lg">No AI recommendations available yet.</p>
                     <p className="text-dark-400 text-sm mt-2">Complete an interview to get personalized recommendations!</p>
                     <button 
                       onClick={fetchAiInsights}
                       className="mt-4 px-6 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors"
                     >
                       Refresh AI Insights
                     </button>
                   </div>
                 )}
               </div>
             </div>
           </div>
         </motion.div>

         {/* Motivation Section */}
         <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8, delay: 0.6 }} className="mt-8">
          <div className="card p-8 relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-3xl"></div>
            <div className="relative z-10">
              <div className="flex items-center gap-3 mb-4">
                <Zap className="w-6 h-6 text-accent-400" />
                <h3 className="text-2xl font-bold text-white">Daily Motivation</h3>
              </div>
              <p className="text-dark-300 text-lg mb-6 leading-relaxed">
                "Success is not final, failure is not fatal: it is the courage to continue that counts. 
                Every interview is a learning opportunity. Keep practicing, stay confident, and you'll achieve your goals!"
              </p>
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-full flex items-center justify-center">
                  <span className="text-white font-semibold">M</span>
                </div>
                <div>
                  <div className="font-semibold text-white">Motivational Quote</div>
                  <div className="text-dark-400">Daily Inspiration</div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Settings Modal */}
      {showSettings && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" onClick={handleClickOutside}>
          <div className="bg-dark-800 rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-hidden">
            {/* Modal Header */}
            <div className="flex items-center justify-between p-6 border-b border-dark-700">
              <h3 className="text-2xl font-bold text-white">Settings</h3>
              <button 
                onClick={handleModalClose}
                className="p-2 text-dark-300 hover:text-white transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Tabs */}
            <div className="flex border-b border-dark-700">
              <button
                onClick={() => setActiveTab('profile')}
                className={`px-6 py-3 text-sm font-medium transition-colors ${
                  activeTab === 'profile'
                    ? 'text-primary-400 border-b-2 border-primary-400'
                    : 'text-dark-300 hover:text-white'
                }`}
              >
                <User className="w-4 h-4 inline mr-2" />
                Profile
              </button>
              <button
                onClick={() => setActiveTab('privacy')}
                className={`px-6 py-3 text-sm font-medium transition-colors ${
                  activeTab === 'privacy'
                    ? 'text-primary-400 border-b-2 border-primary-400'
                    : 'text-dark-300 hover:text-white'
                }`}
              >
                <Shield className="w-4 h-4 inline mr-2" />
                Privacy & Security
              </button>
              <button
                onClick={() => setActiveTab('help')}
                className={`px-6 py-3 text-sm font-medium transition-colors ${
                  activeTab === 'help'
                    ? 'text-primary-400 border-b-2 border-primary-400'
                    : 'text-dark-300 hover:text-white'
                }`}
              >
                <HelpCircle className="w-4 h-4 inline mr-2" />
                Help & Support
              </button>
            </div>

            {/* Tab Content */}
            <div className="p-6 max-h-[60vh] overflow-y-auto">
              {/* Profile Tab */}
              {activeTab === 'profile' && (
                <div>
                  <div className="flex items-center justify-between mb-6">
                    <h4 className="text-xl font-semibold text-white">Edit Profile</h4>
                    {!isEditing && (
                      <button
                        onClick={handleEditClick}
                        className="px-4 py-2 rounded-lg bg-primary-500 text-white hover:bg-primary-600 transition-colors text-sm"
                      >
                        Edit Profile
                      </button>
                    )}
                  </div>

                  {isEditing ? (
                    <form onSubmit={(e) => { e.preventDefault(); handleSaveProfile(); }} className="space-y-4">
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <label htmlFor="full_name" className="block text-dark-200 text-sm font-medium mb-1">Full Name</label>
                          <input
                            type="text"
                            id="full_name"
                            name="full_name"
                            value={editForm.full_name}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="email" className="block text-dark-200 text-sm font-medium mb-1">Email</label>
                          <input
                            type="email"
                            id="email"
                            name="email"
                            value={editForm.email}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="username" className="block text-dark-200 text-sm font-medium mb-1">Username</label>
                          <input
                            type="text"
                            id="username"
                            name="username"
                            value={editForm.username}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="phone_number" className="block text-dark-200 text-sm font-medium mb-1">Phone Number</label>
                          <input
                            type="tel"
                            id="phone_number"
                            name="phone_number"
                            value={editForm.phone_number}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="location" className="block text-dark-200 text-sm font-medium mb-1">Location</label>
                          <input
                            type="text"
                            id="location"
                            name="location"
                            value={editForm.location}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="current_role" className="block text-dark-200 text-sm font-medium mb-1">Current Role</label>
                          <input
                            type="text"
                            id="current_role"
                            name="current_role"
                            value={editForm.current_role}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="company" className="block text-dark-200 text-sm font-medium mb-1">Company</label>
                          <input
                            type="text"
                            id="company"
                            name="company"
                            value={editForm.company}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                        <div>
                          <label htmlFor="years_of_experience" className="block text-dark-200 text-sm font-medium mb-1">Years of Experience</label>
                          <input
                            type="number"
                            id="years_of_experience"
                            name="years_of_experience"
                            value={editForm.years_of_experience}
                            onChange={handleInputChange}
                            className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                        </div>
                      </div>
                      <div>
                        <label htmlFor="bio" className="block text-dark-200 text-sm font-medium mb-1">Bio</label>
                        <textarea
                          id="bio"
                          name="bio"
                          value={editForm.bio}
                          onChange={handleInputChange}
                          className="w-full p-3 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                          rows="4"
                        />
                      </div>
                      <div className="flex justify-end gap-3 pt-4">
                        <button
                          type="button"
                          onClick={handleCancelEdit}
                          className="px-6 py-2 rounded-lg border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 transition-colors"
                        >
                          Cancel
                        </button>
                        <button
                          type="submit"
                          className="px-6 py-2 rounded-lg bg-primary-500 text-white hover:bg-primary-600 transition-colors"
                        >
                          Save Changes
                        </button>
                      </div>
                    </form>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="space-y-4">
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Full Name</label>
                          <p className="text-white">{editForm.full_name || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Email</label>
                          <p className="text-white">{editForm.email || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Username</label>
                          <p className="text-white">{editForm.username || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Phone Number</label>
                          <p className="text-white">{editForm.phone_number || 'Not set'}</p>
                        </div>
                      </div>
                      <div className="space-y-4">
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Location</label>
                          <p className="text-white">{editForm.location || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Current Role</label>
                          <p className="text-white">{editForm.current_role || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Company</label>
                          <p className="text-white">{editForm.company || 'Not set'}</p>
                        </div>
                        <div>
                          <label className="block text-dark-400 text-sm font-medium mb-1">Years of Experience</label>
                          <p className="text-white">{editForm.years_of_experience || 'Not set'}</p>
                        </div>
                      </div>
                      {editForm.bio && (
                        <div className="md:col-span-2">
                          <label className="block text-dark-400 text-sm font-medium mb-1">Bio</label>
                          <p className="text-white">{editForm.bio}</p>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}

              {/* Privacy Tab */}
              {activeTab === 'privacy' && (
                <div>
                  <h4 className="text-xl font-semibold text-white mb-6">Privacy & Security</h4>
                  <div className="space-y-6">
                    <div className="p-4 bg-dark-700 rounded-lg">
                      <h5 className="text-lg font-medium text-white mb-3">Account Security</h5>
                      <div className="space-y-3">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-white font-medium">Two-Factor Authentication</p>
                            <p className="text-dark-400 text-sm">Add an extra layer of security to your account</p>
                          </div>
                          <button className="px-4 py-2 rounded-lg bg-primary-500 text-white hover:bg-primary-600 transition-colors">
                            Enable
                          </button>
                        </div>
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-white font-medium">Password</p>
                            <p className="text-dark-400 text-sm">Change your account password</p>
                          </div>
                          <button 
                            onClick={handleOpenPasswordModal}
                            className="px-4 py-2 rounded-lg border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 transition-colors"
                          >
                            Change
                          </button>
                        </div>
                      </div>
                    </div>

                    <div className="p-4 bg-dark-700 rounded-lg">
                      <h5 className="text-lg font-medium text-white mb-3">Data Privacy</h5>
                      <div className="space-y-3">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-white font-medium">Profile Visibility</p>
                            <p className="text-dark-400 text-sm">Control who can see your profile information</p>
                          </div>
                          <select className="px-3 py-2 rounded-lg bg-dark-600 border border-dark-500 text-white">
                            <option value="public">Public</option>
                            <option value="friends">Friends Only</option>
                            <option value="private">Private</option>
                          </select>
                        </div>
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-white font-medium">Data Export</p>
                            <p className="text-dark-400 text-sm">Download your personal data</p>
                          </div>
                          <button className="px-4 py-2 rounded-lg border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 transition-colors">
                            Export
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Help Tab */}
              {activeTab === 'help' && (
                <div>
                  <h4 className="text-xl font-semibold text-white mb-6">Help & Support</h4>
                  <div className="space-y-6">
                    <div className="p-4 bg-dark-700 rounded-lg">
                      <h5 className="text-lg font-medium text-white mb-3">Frequently Asked Questions</h5>
                      <div className="space-y-3">
                        <details className="group">
                          <summary className="flex items-center justify-between cursor-pointer text-white hover:text-primary-400 transition-colors">
                            <span>How do I upload my resume?</span>
                            <span className="group-open:rotate-180 transition-transform">▼</span>
                          </summary>
                          <p className="text-dark-400 text-sm mt-2 pl-4">
                            Go to the Resume section and click "Upload Resume". You can upload PDF, DOC, or DOCX files up to 10MB.
                          </p>
                        </details>
                        <details className="group">
                          <summary className="flex items-center justify-between cursor-pointer text-white hover:text-primary-400 transition-colors">
                            <span>How do I start an interview?</span>
                            <span className="group-open:rotate-180 transition-transform">▼</span>
                          </summary>
                          <p className="text-dark-400 text-sm mt-2 pl-4">
                            Navigate to the Interview section and click "Start Interview". Make sure your camera and microphone are enabled.
                          </p>
                        </details>
                        <details className="group">
                          <summary className="flex items-center justify-between cursor-pointer text-white hover:text-primary-400 transition-colors">
                            <span>How do I track my progress?</span>
                            <span className="group-open:rotate-180 transition-transform">▼</span>
                          </summary>
                          <p className="text-dark-400 text-sm mt-2 pl-4">
                            Your progress is automatically tracked in the Dashboard. You can view detailed analytics in the Reports section.
                          </p>
                        </details>
                      </div>
                    </div>

                    <div className="p-4 bg-dark-700 rounded-lg">
                      <h5 className="text-lg font-medium text-white mb-3">Contact Support</h5>
                      <div className="space-y-3">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-primary-500 rounded-full flex items-center justify-center">
                            <HelpCircle className="w-5 h-5 text-white" />
                          </div>
                          <div>
                            <p className="text-white font-medium">Email Support</p>
                            <p className="text-dark-400 text-sm">support@example.com</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-secondary-500 rounded-full flex items-center justify-center">
                            <HelpCircle className="w-5 h-5 text-white" />
                          </div>
                          <div>
                            <p className="text-white font-medium">Live Chat</p>
                            <p className="text-dark-400 text-sm">Available 24/7</p>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Password Change Modal */}
      {showPasswordModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-dark-800 rounded-lg shadow-xl w-full max-w-md">
            <div className="flex items-center justify-between p-6 border-b border-dark-700">
              <h3 className="text-xl font-bold text-white">Change Password</h3>
              <button 
                onClick={handlePasswordModalClose} 
                className="p-2 text-dark-300 hover:text-white transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <form onSubmit={handlePasswordChange} className="p-6 space-y-4">
              {/* Success Message */}
              {passwordSuccessMessage && (
                <div className="p-3 bg-green-500/20 border border-green-500/30 rounded-lg">
                  <div className="flex items-center gap-2 text-green-400">
                    <CheckCircle className="w-4 h-4" />
                    <span className="text-sm font-medium">{passwordSuccessMessage}</span>
                  </div>
                </div>
              )}
              <div>
                <label htmlFor="current_password" className="block text-dark-200 text-sm font-medium mb-1">Current Password</label>
                <div className="relative">
                <input
                    type={showPasswords.current ? "text" : "password"}
                  id="current_password"
                  name="current_password"
                  value={passwordForm.current_password}
                  onChange={handlePasswordInputChange}
                    className="w-full p-3 pr-12 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
                  <button
                    type="button"
                    onClick={() => togglePasswordVisibility('current')}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-dark-400 hover:text-white transition-colors"
                  >
                    {showPasswords.current ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                  </button>
                </div>
              </div>
              <div>
                <label htmlFor="new_password" className="block text-dark-200 text-sm font-medium mb-1">New Password</label>
                <div className="relative">
                <input
                    type={showPasswords.new ? "text" : "password"}
                  id="new_password"
                  name="new_password"
                  value={passwordForm.new_password}
                  onChange={handlePasswordInputChange}
                    className="w-full p-3 pr-12 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
                  <button
                    type="button"
                    onClick={() => togglePasswordVisibility('new')}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-dark-400 hover:text-white transition-colors"
                  >
                    {showPasswords.new ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                  </button>
                </div>
                <div className="mt-1 text-xs text-dark-400">
                  Password must be at least 6 characters with lowercase, uppercase, and number
                </div>
                {passwordForm.new_password && (
                  <div className="mt-2">
                    <div className="flex gap-1">
                      {[
                        { label: 'Length', valid: passwordForm.new_password.length >= 6 },
                        { label: 'Lowercase', valid: /[a-z]/.test(passwordForm.new_password) },
                        { label: 'Uppercase', valid: /[A-Z]/.test(passwordForm.new_password) },
                        { label: 'Number', valid: /\d/.test(passwordForm.new_password) }
                      ].map((req, index) => (
                        <div
                          key={index}
                          className={`px-2 py-1 rounded text-xs ${
                            req.valid 
                              ? 'bg-green-500/20 text-green-400 border border-green-500/30' 
                              : 'bg-red-500/20 text-red-400 border border-red-500/30'
                          }`}
                        >
                          {req.label}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
              <div>
                <label htmlFor="confirm_password" className="block text-dark-200 text-sm font-medium mb-1">Confirm New Password</label>
                <div className="relative">
                <input
                    type={showPasswords.confirm ? "text" : "password"}
                  id="confirm_password"
                  name="confirm_password"
                  value={passwordForm.confirm_password}
                  onChange={handlePasswordInputChange}
                    className="w-full p-3 pr-12 rounded-lg bg-dark-700 border border-dark-600 text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
                  <button
                    type="button"
                    onClick={() => togglePasswordVisibility('confirm')}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-dark-400 hover:text-white transition-colors"
                  >
                    {showPasswords.confirm ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                  </button>
              </div>
              </div>
              
              {/* Form validation feedback */}
              {!isPasswordFormValid() && (
                <div className="text-xs text-dark-400 bg-dark-700/50 p-3 rounded-lg">
                  <div className="font-medium mb-2">Complete these requirements:</div>
                  <ul className="space-y-1">
                    {!passwordForm.current_password.trim() && <li>• Enter current password</li>}
                    {!passwordForm.new_password.trim() && <li>• Enter new password</li>}
                    {passwordForm.new_password.trim() && passwordForm.new_password.length < 6 && <li>• Password must be at least 6 characters</li>}
                    {passwordForm.new_password.trim() && !/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(passwordForm.new_password) && <li>• Password must contain lowercase, uppercase, and number</li>}
                    {passwordForm.new_password.trim() && passwordForm.confirm_password.trim() && passwordForm.new_password !== passwordForm.confirm_password && <li>• Passwords do not match</li>}
                    {passwordForm.current_password.trim() && passwordForm.new_password.trim() && passwordForm.current_password === passwordForm.new_password && <li>• New password must be different from current</li>}
                  </ul>
                </div>
              )}
              
              <div className="flex justify-end gap-3 pt-4">
                <button
                  type="button"
                  onClick={handlePasswordModalClose}
                  className="px-6 py-2 rounded-lg border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isChangingPassword || !isPasswordFormValid()}
                  className={`px-6 py-2 rounded-lg transition-colors ${
                    isChangingPassword || !isPasswordFormValid()
                      ? 'bg-gray-500 cursor-not-allowed' 
                      : 'bg-primary-500 text-white hover:bg-primary-600'
                  }`}
                >
                  {isChangingPassword ? (
                    <div className="flex items-center gap-2">
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      Changing...
                    </div>
                  ) : (
                    'Change Password'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
