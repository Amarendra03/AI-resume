import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { 
  Shield, Users, BarChart3, Mail, Settings, LogOut, Bell, 
  Search, Filter, MoreVertical, Eye, UserCheck, UserX, 
  TrendingUp, TrendingDown, Activity, Calendar, Target,
  Send, Download, RefreshCw, Plus, Edit, Trash2, Lock, Unlock,
  FileText, Globe, Palette, Database, Key, BellRing, Zap
} from 'lucide-react';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import api from '../api/axios';
import toast from 'react-hot-toast';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [adminUser, setAdminUser] = useState({});
  const [isLoading, setIsLoading] = useState(true);
  const [isTogglingEmailVerification, setIsTogglingEmailVerification] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [users, setUsers] = useState([]);
  const [filteredUsers, setFilteredUsers] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedUsers, setSelectedUsers] = useState([]);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [showUserDetailsModal, setShowUserDetailsModal] = useState(false);
  const [selectedUserDetails, setSelectedUserDetails] = useState(null);
  const [showTemplateModal, setShowTemplateModal] = useState(false);
  const [editingTemplate, setEditingTemplate] = useState(null);
  const [emailForm, setEmailForm] = useState({
    subject: '',
    message: '',
    recipients: 'all'
  });

  // Analytics data
  const [analytics, setAnalytics] = useState({
    totalUsers: 0,
    activeUsers: 0,
    blockedUsers: 0,
    newUsersToday: 0,
    totalInterviews: 0,
    totalResumes: 0
  });

  // Chart data
  const [chartData, setChartData] = useState({
    userGrowth: [],
    platformActivity: [],
    userTypes: [],
    interviewStats: []
  });

  // Settings data
  const [settings, setSettings] = useState({
    emailTemplates: [
      {
        id: 1,
        name: 'Welcome Email',
        subject: 'Welcome to AI Platform!',
        content: `Dear {{user_name}},

Welcome to our AI-Powered Smart Resume & Interview Platform!

We're excited to have you on board. Here's what you can do with our platform:

• Upload and analyze your resume with AI
• Practice AI-powered interviews
• Track your progress and improvements
• Get personalized feedback and tips

Get started by uploading your first resume or scheduling an interview session.

Best regards,
The AI Platform Team`,
        type: 'welcome',
        isActive: true
      },
      {
        id: 2,
        name: 'Interview Reminder',
        subject: 'Your interview is scheduled',
        content: `Dear {{user_name}},

This is a reminder that your AI interview session is scheduled for {{interview_date}} at {{interview_time}}.

Please make sure to:
• Test your camera and microphone
• Find a quiet environment
• Have your resume ready for reference
• Be prepared to answer technical and behavioral questions

You can access your interview room 5 minutes before the scheduled time.

Good luck!
The AI Platform Team`,
        type: 'reminder',
        isActive: true
      },
      {
        id: 3,
        name: 'Progress Update',
        subject: 'Your weekly progress report',
        content: `Dear {{user_name}},

Here's your weekly progress report:

📊 Interview Performance: {{interview_score}}/10
📈 Resume Score: {{resume_score}}/10
🎯 Confidence Level: {{confidence_level}}/10

Keep up the great work! Continue practicing to improve your skills.

Best regards,
The AI Platform Team`,
        type: 'progress',
        isActive: true
      },
      {
        id: 4,
        name: 'Account Verification',
        subject: 'Verify your email address',
        content: `Dear {{user_name}},

Please verify your email address by clicking the link below:

{{verification_link}}

This link will expire in 24 hours.

If you didn't create an account, please ignore this email.

Best regards,
The AI Platform Team`,
        type: 'verification',
        isActive: true
      }
    ],
    siteSettings: {
      siteName: 'AI Resume & Interview Platform',
      siteDescription: 'Smart resume analysis and AI-powered interviews',
      maintenanceMode: false,
      allowRegistrations: true
    },
    emailSettings: {
      smtpHost: '',
      smtpPort: 587,
      smtpUser: '',
      smtpPassword: '',
      fromEmail: 'noreply@aiplatform.com',
      fromName: 'AI Platform',
      requireEmailVerification: true,
      verificationExpiry: 24
    }
  });

  // Content management
  const [contentSections, setContentSections] = useState({
    homepage: {
      hero: {
        title: 'Master Your Interview Skills',
        subtitle: 'Transform your career with our AI-powered resume analysis and interview coaching platform. Get personalized feedback, practice with confidence, and land your dream job.',
        ctaText: 'Get Started Free'
      },
      features: [
        { 
          title: 'AI Resume Analysis', 
          description: 'Get instant feedback on your resume with AI-powered analysis and improvement suggestions.',
          icon: 'Brain'
        },
        { 
          title: 'AI Interview Coach', 
          description: 'Practice interviews with our AI coach that analyzes your confidence and communication skills.',
          icon: 'Camera'
        },
        { 
          title: 'Gamification', 
          description: 'Earn badges, track progress, and compete with others in a fun learning environment.',
          icon: 'Trophy'
        },
        { 
          title: 'Community Learning', 
          description: 'Connect with peers, share experiences, and learn from success stories.',
          icon: 'Users'
        }
      ]
    },
    demo: {
      videoUrl: 'https://www.youtube.com/embed/dQw4w9WgXcQ',
      title: 'Platform Demo',
      description: 'Watch how our AI-powered platform can transform your interview preparation'
    },
    about: {
      title: 'About Our Platform',
      content: 'We help students and job seekers improve their skills through AI-powered analysis and personalized coaching.'
    }
  });

  useEffect(() => {
    // Get admin user data (authentication is already checked by ProtectedAdminRoute)
    const storedAdmin = localStorage.getItem('admin_user');
    if (storedAdmin && storedAdmin !== 'null' && storedAdmin !== 'undefined') {
      try {
        const adminData = JSON.parse(storedAdmin);
        setAdminUser(adminData);
      } catch (parseError) {
        console.error('Error parsing admin data:', parseError);
      }
    }

    fetchDashboardData();
  }, []); // Remove fetchDashboardData from dependency array to avoid hoisting issue

  // Set default settings tab when settings is selected
  useEffect(() => {
    if (activeTab === 'settings') {
      setActiveTab('settings_site');
    }
  }, [activeTab]);

  const fetchDashboardData = async () => {
    try {
      setIsLoading(true);
      const adminToken = localStorage.getItem('admin_token');
      
      // Fetch analytics
      const analyticsResponse = await api.get('/admin/analytics', {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (analyticsResponse.status === 200) {
        setAnalytics(analyticsResponse.data);
      }

      // Fetch users
      console.log('🔍 AdminDashboard: Making API call to /admin/users...');
      console.log('🔍 AdminDashboard: Admin token:', adminToken ? 'Present' : 'Missing');
      
      const usersResponse = await api.get('/admin/users', {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      console.log('🔍 AdminDashboard: Users API response:', usersResponse.data);
      console.log('🔍 AdminDashboard: Users response status:', usersResponse.status);
      console.log('🔍 AdminDashboard: Full response object:', usersResponse);
      console.log('🔍 AdminDashboard: Response headers:', usersResponse.headers);
      
      if (usersResponse.status === 200) {
        // Handle both array and object responses
        let usersData = [];
        
        if (Array.isArray(usersResponse.data)) {
          usersData = usersResponse.data;
        } else if (usersResponse.data && usersResponse.data.users) {
          usersData = usersResponse.data.users;
        } else if (usersResponse.data && Array.isArray(usersResponse.data.data)) {
          usersData = usersResponse.data.data;
        } else {
          console.log('🔍 AdminDashboard: Unexpected data structure:', usersResponse.data);
          usersData = [];
        }
        
        console.log('🔍 AdminDashboard: Processed users data:', usersData);
        console.log('🔍 AdminDashboard: Number of users:', usersData.length);
        console.log('🔍 AdminDashboard: Looking for vtu21997@veltech.edu.in...');
        
        // Log all user emails to see what's available (with null check)
        if (usersData && usersData.length > 0) {
          console.log('🔍 AdminDashboard: All user emails:', usersData.map(user => user.email));
          console.log('🔍 AdminDashboard: All user usernames:', usersData.map(user => user.username));
          console.log('🔍 AdminDashboard: All user full names:', usersData.map(user => user.full_name));
          console.log('🔍 AdminDashboard: All user IDs:', usersData.map(user => user.id));
          console.log('🔍 AdminDashboard: All user created_at dates:', usersData.map(user => user.created_at));
        } else {
          console.log('🔍 AdminDashboard: No users data available');
        }
        
        // Check if these are dummy/test users (very specific detection)
        const hasDummyUsers = usersData.some(user => 
          user.email === 'demo@example.com' || 
          user.email === 'test@example.com' ||
          user.email === 'admin@example.com' ||
          user.username === 'demo_user' ||
          user.username === 'test_user' ||
          user.username === 'admin_user'
        );
        console.log('🔍 AdminDashboard: Contains dummy users:', hasDummyUsers);
        
        // Check if the specific user exists
        const targetUser = usersData.find(user => 
          user.email === 'vtu21997@veltech.edu.in' || 
          user.email === 'vtu21998@veltech.edu.in' ||
          user.email?.toLowerCase().includes('vtu21997') ||
          user.email?.toLowerCase().includes('vtu21998')
        );
        console.log('🔍 AdminDashboard: Target user found:', targetUser);
        
        // Also check for any recent users (created in last 24 hours)
        const recentUsers = usersData.filter(user => {
          if (!user.created_at) return false;
          const userCreated = new Date(user.created_at);
          const oneDayAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
          return userCreated > oneDayAgo;
        });
        console.log('🔍 AdminDashboard: Recent users (last 24 hours):', recentUsers);
        
        // Convert status to is_active for frontend compatibility
        const processedUsers = usersData.map(user => ({
          ...user,
          is_active: user.status === 'active'
        }));
        
        console.log('🔍 AdminDashboard: Processed users with is_active:', processedUsers.map(u => ({ id: u.id, email: u.email, is_active: u.is_active })));
        
        setUsers(processedUsers);
        setFilteredUsers(processedUsers);
      } else {
        console.error('🔍 AdminDashboard: Users API error:', usersResponse.status, usersResponse.data);
        console.error('🔍 AdminDashboard: Error response:', usersResponse);
        
        // Set empty users array on error
        setUsers([]);
        setFilteredUsers([]);
      }

    // Fetch chart data
      const chartResponse = await api.get('/admin/charts', {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (chartResponse.status === 200) {
        setChartData(chartResponse.data);
      }

      // Fetch settings (including email settings)
      const settingsResponse = await api.get('/admin/settings', {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (settingsResponse.status === 200) {
        const settings = settingsResponse.data;
        setSettings(prev => ({
          ...prev,
          emailSettings: {
            ...prev.emailSettings,
            requireEmailVerification: settings.requireEmailVerification || true,
            verificationExpiry: settings.emailVerificationExpiry || 24
          }
        }));
      }

      
      if (settingsResponse.status === 200) {
        setSettings(settingsResponse.data);
      }

      // Fetch content sections
      const contentResponse = await api.get('/admin/content', {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (contentResponse.status === 200) {
        // Ensure all required sections exist
        const contentData = contentResponse.data;
        setContentSections({
          homepage: contentData.homepage || {
            hero: { title: '', subtitle: '', ctaText: '' },
            features: []
          },
          demo: contentData.demo || {
            videoUrl: 'https://www.youtube.com/embed/dQw4w9WgXcQ',
            title: 'Platform Demo',
            description: 'Watch how our AI-powered platform can transform your interview preparation'
          },
          about: contentData.about || {
            title: 'About Our Platform',
            content: 'We help students and job seekers improve their skills through AI-powered analysis and personalized coaching.'
          },
        });
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      if (error.response?.status === 401) {
        localStorage.removeItem('admin_token');
        localStorage.removeItem('admin_user');
        navigate('/admin/login', { replace: true });
        return;
      }
      // Use mock data if API fails
      setAnalytics({
        totalUsers: 1247,
        activeUsers: 892,
        blockedUsers: 23,
        newUsersToday: 45,
        totalInterviews: 2156,
        totalResumes: 1893
      });
      setChartData({
        userGrowth: [
          { month: 'Jan', users: 120 },
          { month: 'Feb', users: 180 },
          { month: 'Mar', users: 250 },
          { month: 'Apr', users: 320 },
          { month: 'May', users: 450 },
          { month: 'Jun', users: 680 },
          { month: 'Jul', users: 890 },
          { month: 'Aug', users: 1100 },
          { month: 'Sep', users: 1247 }
        ],
        platformActivity: [
          { day: 'Mon', interviews: 45, resumes: 67 },
          { day: 'Tue', interviews: 52, resumes: 78 },
          { day: 'Wed', interviews: 48, resumes: 71 },
          { day: 'Thu', interviews: 61, resumes: 89 },
          { day: 'Fri', interviews: 55, resumes: 82 },
          { day: 'Sat', interviews: 38, resumes: 56 },
          { day: 'Sun', interviews: 42, resumes: 63 }
        ]
      });
      toast.error('Failed to load dashboard data, using mock data');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_user');
    navigate('/admin/login', { replace: true });
  };

  const handleEmailSend = async (e) => {
    e.preventDefault();
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.post('/admin/send-email', emailForm, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        toast.success('Email sent successfully!');
        setShowEmailModal(false);
        setEmailForm({ subject: '', message: '', recipients: 'all' });
      }
    } catch (error) {
      console.error('Error sending email:', error);
      toast.error('Failed to send email');
    }
  };

  const handleViewUserDetails = (user) => {
    setSelectedUserDetails(user);
    setShowUserDetailsModal(true);
  };

  const handleSaveSettings = async () => {
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.put('/admin/settings', settings, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        toast.success('Settings saved successfully!');
      }
    } catch (error) {
      console.error('Error saving settings:', error);
      toast.error('Failed to save settings');
    }
  };

  const handleSaveContent = async () => {
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.put('/admin/content', contentSections, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        toast.success('Content updated successfully!');
        
        // Store updated content in localStorage for frontend to use
        localStorage.setItem('updated_content', JSON.stringify(contentSections));
        
        // Show instructions for frontend refresh
        toast.success('Content saved! Open the frontend in a new tab to see changes.');
        
        // Optionally, open frontend in new tab
        setTimeout(() => {
          window.open('/', '_blank');
        }, 2000);
      }
    } catch (error) {
      console.error('Error saving content:', error);
      toast.error('Failed to save content');
    }
  };

  const handleTestEmailConfig = async () => {
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.post('/admin/test-email', {
        smtpHost: settings.emailSettings.smtpHost,
        smtpPort: settings.emailSettings.smtpPort,
        smtpUser: settings.emailSettings.smtpUser,
        smtpPassword: settings.emailSettings.smtpPassword,
        fromEmail: settings.emailSettings.fromEmail,
        fromName: settings.emailSettings.fromName
      }, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        toast.success('Email configuration test successful!');
      }
    } catch (error) {
      console.error('Error testing email config:', error);
      toast.error('Email configuration test failed');
    }
  };

  const handleToggleEmailVerification = async () => {
    try {
      setIsTogglingEmailVerification(true);
      const adminToken = localStorage.getItem('admin_token');
      
      if (!adminToken) {
        toast.error('Admin authentication required. Please login again.');
        return;
      }

      const response = await api.put('/admin/settings', {
        requireEmailVerification: !settings.emailSettings.requireEmailVerification
      }, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        const newValue = !settings.emailSettings.requireEmailVerification;
        setSettings(prev => ({
          ...prev,
          emailSettings: { ...prev.emailSettings, requireEmailVerification: newValue }
        }));
        toast.success(`Email verification ${newValue ? 'enabled' : 'disabled'} successfully!`);
        
        // Show additional info about the change
        if (newValue) {
          toast.info('New users will now need to verify their email before login.');
        } else {
          toast.info('New users can now login immediately without email verification.');
        }
      }
    } catch (error) {
      console.error('Error toggling email verification:', error);
      
      // Enhanced error handling
      if (error.response) {
        const status = error.response.status;
        const message = error.response.data?.detail || error.response.data?.message;
        
        switch (status) {
          case 401:
            toast.error('Authentication failed. Please login again.');
            break;
          case 403:
            toast.error('Access denied. Admin privileges required.');
            break;
          case 404:
            toast.error('Email settings endpoint not found. Please contact support.');
            break;
          case 500:
            toast.error('Server error. Please try again later.');
            break;
          default:
            toast.error(message || 'Failed to toggle email verification');
        }
      } else if (error.request) {
        toast.error('Network error. Please check your connection.');
      } else {
        toast.error('An unexpected error occurred. Please try again.');
      }
    } finally {
      setIsTogglingEmailVerification(false);
    }
  };

  const handleEditTemplate = (template) => {
    setEditingTemplate(template);
    setShowTemplateModal(true);
  };

  const handleSaveTemplate = () => {
    if (editingTemplate) {
      setSettings(prev => ({
        ...prev,
        emailTemplates: prev.emailTemplates.map(template =>
          template.id === editingTemplate.id ? editingTemplate : template
        )
      }));
      setShowTemplateModal(false);
      setEditingTemplate(null);
      toast.success('Email template updated successfully!');
    }
  };

  const handleSendTemplateEmail = async (template) => {
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.post('/admin/send-email', {
        subject: template.subject,
        message: template.content,
        recipients: 'all'
      }, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });
      
      if (response.status === 200) {
        toast.success(`Email sent successfully using ${template.name} template!`);
      }
    } catch (error) {
      console.error('Error sending template email:', error);
      toast.error('Failed to send email');
    }
  };

  const handleSearch = (term) => {
    setSearchTerm(term);
    if (term.trim() === '') {
      setFilteredUsers(users);
    } else {
      const filtered = users.filter(user => {
        const searchTerm = term.toLowerCase();
        const username = user.username?.toLowerCase() || '';
        const email = user.email?.toLowerCase() || '';
        const fullName = user.full_name?.toLowerCase() || '';
        
        return username.includes(searchTerm) ||
               email.includes(searchTerm) ||
               fullName.includes(searchTerm);
      });
      setFilteredUsers(filtered);
    }
  };

  const handleUserAction = async (userId, action) => {
    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.post(`/admin/users/${userId}/${action}`, {}, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });

      if (response.status === 200) {
        toast.success(`User ${action === 'block' ? 'blocked' : 'unblocked'} successfully`);
        // Update local state
        setUsers(prev => prev.map(user => 
          user.id === userId 
            ? { ...user, is_active: action === 'unblock', status: action === 'unblock' ? 'active' : 'inactive' }
            : user
        ));
        setFilteredUsers(prev => prev.map(user => 
          user.id === userId 
            ? { ...user, is_active: action === 'unblock', status: action === 'unblock' ? 'active' : 'inactive' }
            : user
        ));
      }
    } catch (error) {
      console.error(`Error ${action}ing user:`, error);
      toast.error(`Failed to ${action} user`);
    }
  };

  const handleBulkAction = async (action) => {
    if (selectedUsers.length === 0) {
      toast.error('Please select users first');
      return;
    }

    try {
      const adminToken = localStorage.getItem('admin_token');
      const response = await api.post(`/admin/users/bulk/${action}`, {
        user_ids: selectedUsers
      }, {
        headers: { 'Authorization': `Bearer ${adminToken}` }
      });

      if (response.status === 200) {
        toast.success(`Bulk ${action} completed successfully`);
        setSelectedUsers([]);
        fetchDashboardData(); // Refresh data
      }
    } catch (error) {
      console.error(`Error in bulk ${action}:`, error);
      toast.error(`Failed to ${action} users`);
    }
  };



  const toggleUserSelection = (userId) => {
    setSelectedUsers(prev => 
      prev.includes(userId) 
        ? prev.filter(id => id !== userId)
        : [...prev, userId]
    );
  };

  const selectAllUsers = () => {
    if (selectedUsers.length === filteredUsers.length) {
      setSelectedUsers([]);
    } else {
      setSelectedUsers(filteredUsers.map(user => user.id));
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-red-500 mx-auto mb-4"></div>
          <p className="text-white text-lg">Loading Admin Dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900">
      {/* Header */}
      <header className="bg-dark-800/50 backdrop-blur-sm border-b border-dark-700">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 bg-gradient-to-r from-red-500 to-blue-500 rounded-lg flex items-center justify-center">
              <Shield className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white">Admin Dashboard</h1>
          </div>
          <div className="flex items-center gap-4">
            <button className="relative p-2 text-dark-300 hover:text-white transition-colors">
              <Bell className="w-6 h-6" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>
            <div className="flex items-center gap-2 text-white">
              <span className="text-sm">Welcome, {adminUser.username}</span>
              <span className="text-xs bg-red-500 px-2 py-1 rounded-full">Admin</span>
            </div>
            <button onClick={handleLogout} className="p-2 text-dark-300 hover:text-white transition-colors">
              <LogOut className="w-6 h-6" />
            </button>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="border-b border-dark-700">
        <div className="container mx-auto px-4">
          <nav className="flex space-x-8">
            {[
              { id: 'overview', label: 'Overview', icon: BarChart3 },
              { id: 'users', label: 'User Management', icon: Users },
              { id: 'analytics', label: 'Analytics', icon: TrendingUp },
              { id: 'communications', label: 'Communications', icon: Mail },
              { id: 'settings', label: 'Settings', icon: Settings }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 py-4 px-2 border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-red-500 text-red-400'
                    : 'border-transparent text-dark-300 hover:text-white'
                }`}
              >
                <tab.icon className="w-5 h-5" />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <h2 className="text-3xl font-bold text-white mb-8">Dashboard Overview</h2>
            
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              {[
                { title: 'Total Users', value: analytics.totalUsers, icon: Users, color: 'from-blue-500 to-blue-600', change: '+12%' },
                { title: 'Active Users', value: analytics.activeUsers, icon: UserCheck, color: 'from-green-500 to-green-600', change: '+8%' },
                { title: 'Total Interviews', value: analytics.totalInterviews, icon: Target, color: 'from-purple-500 to-purple-600', change: '+15%' },
                { title: 'Total Resumes', value: analytics.totalResumes, icon: BarChart3, color: 'from-orange-500 to-orange-600', change: '+10%' }
              ].map((stat, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                  className="card p-6"
                >
                  <div className="flex items-center justify-between mb-4">
                    <div className={`w-12 h-12 rounded-lg bg-gradient-to-r ${stat.color} flex items-center justify-center text-white`}>
                      <stat.icon className="w-6 h-6" />
                    </div>
                    <span className="text-green-400 text-sm font-medium">{stat.change}</span>
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-1">{stat.value}</h3>
                  <p className="text-dark-300 text-sm">{stat.title}</p>
                </motion.div>
              ))}
            </div>

            {/* Real Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">User Growth</h3>
                <div className="h-64">
                  <Line
                    data={{
                      labels: chartData.userGrowth?.map(item => item.month) || ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep'],
                      datasets: [
                        {
                          label: 'Total Users',
                          data: chartData.userGrowth?.map(item => item.users) || [120, 180, 250, 320, 450, 680, 890, 1100, 1247],
                          borderColor: 'rgb(59, 130, 246)',
                          backgroundColor: 'rgba(59, 130, 246, 0.1)',
                          tension: 0.4,
                          fill: true
                        }
                      ]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          labels: {
                            color: '#9ca3af'
                          }
                        }
                      },
                      scales: {
                        x: {
                          ticks: { color: '#9ca3af' },
                          grid: { color: '#374151' }
                        },
                        y: {
                          ticks: { color: '#9ca3af' },
                          grid: { color: '#374151' }
                        }
                      }
                    }}
                  />
                </div>
              </div>
              
              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">Platform Activity</h3>
                <div className="h-64">
                  <Bar
                    data={{
                      labels: chartData.platformActivity?.map(item => item.day) || ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                      datasets: [
                        {
                          label: 'Interviews',
                          data: chartData.platformActivity?.map(item => item.interviews) || [45, 52, 48, 61, 55, 38, 42],
                          backgroundColor: 'rgba(147, 51, 234, 0.8)',
                          borderColor: 'rgb(147, 51, 234)',
                          borderWidth: 1
                        },
                        {
                          label: 'Resumes',
                          data: chartData.platformActivity?.map(item => item.resumes) || [67, 78, 71, 89, 82, 56, 63],
                          backgroundColor: 'rgba(251, 146, 60, 0.8)',
                          borderColor: 'rgb(251, 146, 60)',
                          borderWidth: 1
                        }
                      ]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          labels: {
                            color: '#9ca3af'
                          }
                        }
                      },
                      scales: {
                        x: {
                          ticks: { color: '#9ca3af' },
                          grid: { color: '#374151' }
                        },
                        y: {
                          ticks: { color: '#9ca3af' },
                          grid: { color: '#374151' }
                        }
                      }
                    }}
                  />
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* User Management Tab */}
        {activeTab === 'users' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-3xl font-bold text-white">User Management</h2>
              <div className="flex items-center gap-3">
                <button
                  onClick={() => fetchDashboardData()}
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2"
                  title="Refresh Users"
                >
                  <RefreshCw className="w-4 h-4" />
                  Refresh Users
                </button>
                <button
                  onClick={async () => {
                    try {
                      const adminToken = localStorage.getItem('admin_token');
                      console.log('🧪 Testing API endpoint manually...');
                      const response = await api.get('/admin/users', {
                        headers: { 'Authorization': `Bearer ${adminToken}` }
                      });
                      console.log('🧪 Manual API test result:', response.data);
                      alert(`API Test Result: ${response.status} - Found ${Array.isArray(response.data) ? response.data.length : response.data?.users?.length || 0} users`);
                    } catch (error) {
                      console.error('🧪 Manual API test failed:', error);
                      alert(`API Test Failed: ${error.message}`);
                    }
                  }}
                  className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors flex items-center gap-2"
                  title="Test API"
                >
                  🧪 Test API
                </button>
                <button
                  onClick={async () => {
                    try {
                      const adminToken = localStorage.getItem('admin_token');
                      console.log('🔄 Force refreshing from database...');
                      
                      // Clear any cached data
                      setUsers([]);
                      setFilteredUsers([]);
                      
                      // Make fresh API call with cache-busting
                      const response = await api.get('/admin/users', {
                        headers: { 
                          'Authorization': `Bearer ${adminToken}`,
                          'Cache-Control': 'no-cache',
                          'Pragma': 'no-cache'
                        }
                      });
                      
                      console.log('🔄 Fresh API response:', response.data);
                      
                      let usersData = [];
                      if (Array.isArray(response.data)) {
                        usersData = response.data;
                      } else if (response.data && response.data.users) {
                        usersData = response.data.users;
                      } else if (response.data && Array.isArray(response.data.data)) {
                        usersData = response.data.data;
                      }
                      
                      setUsers(usersData);
                      setFilteredUsers(usersData);
                      
                      alert(`Fresh data loaded: ${usersData.length} users found`);
                    } catch (error) {
                      console.error('🔄 Force refresh failed:', error);
                      alert(`Force refresh failed: ${error.message}`);
                    }
                  }}
                  className="px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 transition-colors flex items-center gap-2"
                  title="Force Refresh from Database"
                >
                  🔄 Force Refresh
                </button>
                <button
                  onClick={() => handleBulkAction('block')}
                  disabled={selectedUsers.length === 0}
                  className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  <Lock className="w-4 h-4" />
                  Block Selected
                </button>
                <button
                  onClick={() => handleBulkAction('unblock')}
                  disabled={selectedUsers.length === 0}
                  className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  <Unlock className="w-4 h-4" />
                  Unblock Selected
                </button>
                <button
                  onClick={() => {
                    if (selectedUsers.length > 0) {
                      const selectedEmails = selectedUsers.map(id => {
                        const user = users.find(u => u.id === id);
                        return user ? user.email : null;
                      }).filter(Boolean).join(', ');
                      setEmailForm(prev => ({ ...prev, recipients: selectedEmails }));
                    } else {
                      setEmailForm(prev => ({ ...prev, recipients: 'all' }));
                    }
                    setShowEmailModal(true);
                  }}
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2"
                >
                  <Mail className="w-4 h-4" />
                  {selectedUsers.length > 0 ? `Email Selected (${selectedUsers.length})` : 'Email All Users'}
                </button>
              </div>
            </div>

            {/* Search and Filters */}
            <div className="card p-4 mb-6">
              <div className="flex items-center gap-4">
                <div className="flex-1">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-dark-400" />
                    <input
                      type="text"
                      placeholder="Search users by name, email, or username..."
                      value={searchTerm}
                      onChange={(e) => handleSearch(e.target.value)}
                      className="w-full pl-10 pr-4 py-2 bg-dark-700 border border-dark-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-red-500"
                    />
                  </div>
                </div>
                <button
                  onClick={fetchDashboardData}
                  className="p-2 text-dark-300 hover:text-white transition-colors"
                >
                  <RefreshCw className="w-5 h-5" />
                </button>
              </div>
              <div className="mt-3 text-sm text-dark-300">
                Showing {filteredUsers.length} of {users.length} users
                {users.length > 0 && (
                  <span className="ml-2 text-green-400">
                    (Last updated: {new Date().toLocaleTimeString()})
                  </span>
                )}
                {users.some(user => {
                  if (!user.created_at) return false;
                  const userCreated = new Date(user.created_at);
                  const oneDayAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
                  return userCreated > oneDayAgo;
                }) && (
                  <span className="ml-2 text-blue-400 font-medium">
                    ✨ New users detected!
                  </span>
                )}
                {users.some(user => 
                  user.email === 'demo@example.com' || 
                  user.email === 'test@example.com' ||
                  user.email === 'admin@example.com' ||
                  user.username === 'demo_user' ||
                  user.username === 'test_user' ||
                  user.username === 'admin_user'
                ) && (
                  <span className="ml-2 text-yellow-400 font-medium">
                    ⚠️ Dummy users detected - check backend!
                  </span>
                )}
              </div>
            </div>

            {/* Users Table */}
            <div className="card overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-dark-700">
                    <tr>
                      <th className="px-4 py-3 text-left">
                        <input
                          type="checkbox"
                          checked={selectedUsers.length === filteredUsers.length && filteredUsers.length > 0}
                          onChange={selectAllUsers}
                          className="w-4 h-4 text-red-500 bg-dark-600 border-dark-500 rounded focus:ring-red-500"
                        />
                      </th>
                      <th className="px-4 py-3 text-left text-white font-medium">User</th>
                      <th className="px-4 py-3 text-left text-white font-medium">Email</th>
                      <th className="px-4 py-3 text-left text-white font-medium">Status</th>
                      <th className="px-4 py-3 text-left text-white font-medium">Joined</th>
                      <th className="px-4 py-3 text-left text-white font-medium">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-dark-700">
                    {filteredUsers && filteredUsers.length > 0 ? (
                      filteredUsers.map((user) => (
                        <tr key={user.id} className="hover:bg-dark-700/50">
                        <td className="px-4 py-3">
                          <input
                            type="checkbox"
                            checked={selectedUsers.includes(user.id)}
                            onChange={() => toggleUserSelection(user.id)}
                            className="w-4 h-4 text-red-500 bg-dark-600 border-dark-500 rounded focus:ring-red-500"
                          />
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full flex items-center justify-center">
                              <span className="text-white text-sm font-medium">
                                {(user.username || user.email || 'U')?.charAt(0).toUpperCase()}
                              </span>
                            </div>
                            <div>
                              <div className="flex items-center gap-2">
                                <p className="text-white font-medium">{user.full_name || user.username || user.email || 'Unknown User'}</p>
                                {user.created_at && (() => {
                                  const userCreated = new Date(user.created_at);
                                  const oneDayAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
                                  return userCreated > oneDayAgo;
                                })() && (
                                  <span className="px-2 py-1 bg-blue-500/20 text-blue-400 text-xs rounded-full border border-blue-500/30">
                                    New
                                  </span>
                                )}
                              </div>
                              <p className="text-dark-400 text-sm">@{user.username || 'no-username'}</p>
                            </div>
                          </div>
                        </td>
                        <td className="px-4 py-3 text-white">{user.email || 'No email'}</td>
                        <td className="px-4 py-3">
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            user.is_active 
                              ? 'bg-green-500/20 text-green-400 border border-green-500/30'
                              : 'bg-red-500/20 text-red-400 border border-red-500/30'
                          }`}>
                            {user.is_active ? 'Active' : 'Blocked'}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-dark-300 text-sm">
                          {user.created_at ? new Date(user.created_at).toLocaleDateString() : 'Unknown'}
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <button
                              onClick={() => handleUserAction(user.id, user.is_active ? 'block' : 'unblock')}
                              className={`p-2 rounded-lg transition-colors ${
                                user.is_active
                                  ? 'text-red-400 hover:text-red-300 hover:bg-red-500/20'
                                  : 'text-green-400 hover:text-green-300 hover:bg-green-500/20'
                              }`}
                              title={user.is_active ? 'Block User' : 'Unblock User'}
                            >
                              {user.is_active ? <Lock className="w-4 h-4" /> : <Unlock className="w-4 h-4" />}
                            </button>
                            <button 
                              onClick={() => handleViewUserDetails(user)}
                              className="p-2 text-blue-400 hover:text-blue-300 hover:bg-blue-500/20 rounded-lg transition-colors" 
                              title="View Details"
                            >
                              <Eye className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))
                    ) : (
                      <tr>
                        <td colSpan="7" className="px-4 py-8 text-center text-gray-400">
                          No users found
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </motion.div>
        )}

        {/* Analytics Tab */}
        {activeTab === 'analytics' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-3xl font-bold text-white">Advanced Analytics</h2>
              <div className="flex items-center gap-3">
                <button
                  onClick={fetchDashboardData}
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 flex items-center gap-2"
                >
                  <RefreshCw className="w-4 h-4" />
                  Refresh Data
                </button>
                <button className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 flex items-center gap-2">
                  <Download className="w-4 h-4" />
                  Export Report
                </button>
          </div>
            </div>

            {/* Detailed Analytics Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">User Demographics</h3>
                <div className="h-48">
                  <Doughnut
                    data={{
                      labels: ['Students', 'Professionals', 'Job Seekers', 'Others'],
                      datasets: [{
                        data: [45, 30, 20, 5],
                        backgroundColor: [
                          'rgba(59, 130, 246, 0.8)',
                          'rgba(16, 185, 129, 0.8)',
                          'rgba(251, 146, 60, 0.8)',
                          'rgba(147, 51, 234, 0.8)'
                        ],
                        borderColor: [
                          'rgb(59, 130, 246)',
                          'rgb(16, 185, 129)',
                          'rgb(251, 146, 60)',
                          'rgb(147, 51, 234)'
                        ],
                        borderWidth: 2
                      }]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          position: 'bottom',
                          labels: { color: '#9ca3af' }
                        }
                      }
                    }}
                  />
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Interview Performance</h3>
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Average Score</span>
                    <span className="text-white font-semibold">7.8/10</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Completion Rate</span>
                    <span className="text-white font-semibold">89%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Confidence Level</span>
                    <span className="text-white font-semibold">7.2/10</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Improvement Rate</span>
                    <span className="text-green-400 font-semibold">+15%</span>
                  </div>
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Resume Analysis Stats</h3>
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Average Score</span>
                    <span className="text-white font-semibold">6.9/10</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">ATS Compatibility</span>
                    <span className="text-white font-semibold">78%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Keyword Match</span>
                    <span className="text-white font-semibold">72%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-dark-300">Improvement Rate</span>
                    <span className="text-green-400 font-semibold">+22%</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Time Series Analytics */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">Monthly Trends</h3>
                <div className="h-64">
                  <Line
                    data={{
                      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                      datasets: [
                        {
                          label: 'New Users',
                          data: [120, 180, 250, 320, 450, 680],
                          borderColor: 'rgb(59, 130, 246)',
                          backgroundColor: 'rgba(59, 130, 246, 0.1)',
                          tension: 0.4
                        },
                        {
                          label: 'Active Users',
                          data: [100, 150, 200, 280, 380, 520],
                          borderColor: 'rgb(16, 185, 129)',
                          backgroundColor: 'rgba(16, 185, 129, 0.1)',
                          tension: 0.4
                        }
                      ]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: { labels: { color: '#9ca3af' } }
                      },
                      scales: {
                        x: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } },
                        y: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } }
                      }
                    }}
                  />
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">Feature Usage</h3>
                <div className="h-64">
                  <Bar
                    data={{
                      labels: ['Resume Analysis', 'AI Interviews', 'Progress Tracking', 'Community'],
                      datasets: [{
                        label: 'Usage Count',
                        data: [1893, 2156, 1247, 892],
                        backgroundColor: [
                          'rgba(59, 130, 246, 0.8)',
                          'rgba(147, 51, 234, 0.8)',
                          'rgba(16, 185, 129, 0.8)',
                          'rgba(251, 146, 60, 0.8)'
                        ],
                        borderColor: [
                          'rgb(59, 130, 246)',
                          'rgb(147, 51, 234)',
                          'rgb(16, 185, 129)',
                          'rgb(251, 146, 60)'
                        ],
                        borderWidth: 1
                      }]
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: { display: false }
                      },
                      scales: {
                        x: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } },
                        y: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } }
                      }
                    }}
                  />
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Communications Tab */}
        {activeTab === 'communications' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-3xl font-bold text-white">Communications</h2>
              <button
                onClick={() => setShowEmailModal(true)}
                className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 flex items-center gap-2"
              >
                <Plus className="w-4 h-4" />
                Send Email
              </button>
          </div>

            {/* Email Templates Section */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">Email Templates</h3>
                <div className="space-y-4">
                  {settings.emailTemplates && settings.emailTemplates.length > 0 ? (
                    settings.emailTemplates.map((template) => (
                    <div key={template.id} className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">{template.name}</h4>
                        <p className="text-dark-300 text-sm">{template.subject}</p>
                        <span className={`text-xs px-2 py-1 rounded-full ${
                          template.isActive 
                            ? 'bg-green-500/20 text-green-400' 
                            : 'bg-red-500/20 text-red-400'
                        }`}>
                          {template.isActive ? 'Active' : 'Inactive'}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <button 
                          onClick={() => handleEditTemplate(template)}
                          className="p-2 text-blue-400 hover:text-blue-300 hover:bg-blue-500/20 rounded-lg transition-colors"
                          title="Edit Template"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        <button 
                          onClick={() => handleSendTemplateEmail(template)}
                          className="p-2 text-green-400 hover:text-green-300 hover:bg-green-500/20 rounded-lg transition-colors"
                          title="Send Email"
                        >
                          <Send className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))
                  ) : (
                    <p className="text-gray-400 text-center py-4">No email templates found</p>
                  )}
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-xl font-semibold text-white mb-4">Quick Actions</h3>
                <div className="space-y-4">
                  <button className="w-full p-4 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-lg hover:from-blue-600 hover:to-blue-700 transition-all flex items-center gap-3">
                    <BellRing className="w-5 h-5" />
                    <div className="text-left">
                      <h4 className="font-medium">Send Welcome Email</h4>
                      <p className="text-blue-100 text-sm">To all new users</p>
                    </div>
                  </button>
                  
                  <button className="w-full p-4 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-lg hover:from-green-600 hover:to-green-700 transition-all flex items-center gap-3">
                    <Zap className="w-5 h-5" />
                    <div className="text-left">
                      <h4 className="font-medium">Send Progress Report</h4>
                      <p className="text-green-100 text-sm">Weekly updates to users</p>
                    </div>
                  </button>
                  
                  <button className="w-full p-4 bg-gradient-to-r from-purple-500 to-purple-600 text-white rounded-lg hover:from-purple-600 hover:to-purple-700 transition-all flex items-center gap-3">
                    <Mail className="w-5 h-5" />
                    <div className="text-left">
                      <h4 className="font-medium">Bulk Email Campaign</h4>
                      <p className="text-purple-100 text-sm">Custom message to selected users</p>
                    </div>
                  </button>
                </div>
              </div>
            </div>

            {/* Email Statistics */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="card p-6 text-center">
                <div className="w-12 h-12 bg-blue-500 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Mail className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-2xl font-bold text-white mb-1">2,847</h3>
                <p className="text-dark-300 text-sm">Emails Sent</p>
              </div>
              
              <div className="card p-6 text-center">
                <div className="w-12 h-12 bg-green-500 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <UserCheck className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-2xl font-bold text-white mb-1">2,156</h3>
                <p className="text-dark-300 text-sm">Delivered</p>
              </div>
              
              <div className="card p-6 text-center">
                <div className="w-12 h-12 bg-orange-500 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Eye className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-2xl font-bold text-white mb-1">1,892</h3>
                <p className="text-dark-300 text-sm">Opened</p>
              </div>
              
              <div className="card p-6 text-center">
                <div className="w-12 h-12 bg-purple-500 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <TrendingUp className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-2xl font-bold text-white mb-1">87.6%</h3>
                <p className="text-dark-300 text-sm">Open Rate</p>
              </div>
            </div>
          </motion.div>
        )}

        {/* Settings Tab */}
        {(activeTab === 'settings' || activeTab.startsWith('settings_')) && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-3xl font-bold text-white">Settings & Configuration</h2>
              <button 
                onClick={handleSaveSettings}
                className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 flex items-center gap-2"
              >
                <Database className="w-4 h-4" />
                Save All Changes
              </button>
            </div>

            {/* Settings Navigation */}
            <div className="flex space-x-1 mb-8 bg-dark-700 rounded-lg p-1">
              {[
                { id: 'site', label: 'Site Settings', icon: Globe },
                { id: 'email', label: 'Email Settings', icon: Mail },
                { id: 'content', label: 'Content Management', icon: FileText },
                { id: 'security', label: 'Security', icon: Shield }
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(`settings_${tab.id}`)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-md transition-colors ${
                    activeTab === `settings_${tab.id}`
                      ? 'bg-blue-500 text-white'
                      : 'text-dark-300 hover:text-white hover:bg-dark-600'
                  }`}
                >
                  <tab.icon className="w-4 h-4" />
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Site Settings */}
            {activeTab === 'settings_site' && (
              <div className="space-y-6">
                <div className="card p-6">
                  <h3 className="text-xl font-semibold text-white mb-4">General Site Settings</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">Site Name</label>
                      <input
                        type="text"
                        value={settings.siteSettings.siteName}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          siteSettings: { ...prev.siteSettings, siteName: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">Site Description</label>
                      <input
                        type="text"
                        value={settings.siteSettings.siteDescription}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          siteSettings: { ...prev.siteSettings, siteDescription: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">Maintenance Mode</h4>
                        <p className="text-dark-300 text-sm">Temporarily disable the platform</p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={settings.siteSettings.maintenanceMode}
                          onChange={(e) => setSettings(prev => ({
                            ...prev,
                            siteSettings: { ...prev.siteSettings, maintenanceMode: e.target.checked }
                          }))}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-dark-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-500"></div>
                      </label>
                    </div>
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">Allow Registrations</h4>
                        <p className="text-dark-300 text-sm">Enable new user registrations</p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={settings.siteSettings.allowRegistrations}
                          onChange={(e) => setSettings(prev => ({
                            ...prev,
                            siteSettings: { ...prev.siteSettings, allowRegistrations: e.target.checked }
                          }))}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-dark-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-green-500"></div>
                      </label>
                    </div>
                  </div>
                </div>
          </div>
        )}

            {/* Email Settings */}
            {activeTab === 'settings_email' && (
              <div className="space-y-6">
                <div className="card p-6">
                  <h3 className="text-xl font-semibold text-white mb-4">SMTP Configuration</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">SMTP Host</label>
                      <input
                        type="text"
                        value={settings.emailSettings.smtpHost}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, smtpHost: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                        placeholder="smtp.gmail.com"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">SMTP Port</label>
                      <input
                        type="number"
                        value={settings.emailSettings.smtpPort}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, smtpPort: parseInt(e.target.value) }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">SMTP Username</label>
                      <input
                        type="text"
                        value={settings.emailSettings.smtpUser}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, smtpUser: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">SMTP Password</label>
                      <input
                        type="password"
                        value={settings.emailSettings.smtpPassword}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, smtpPassword: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">From Email</label>
                      <input
                        type="email"
                        value={settings.emailSettings.fromEmail}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, fromEmail: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-dark-200 text-sm font-medium mb-2">From Name</label>
                      <input
                        type="text"
                        value={settings.emailSettings.fromName}
                        onChange={(e) => setSettings(prev => ({
                          ...prev,
                          emailSettings: { ...prev.emailSettings, fromName: e.target.value }
                        }))}
                        className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                      />
                    </div>
                  </div>
                  <div className="mt-6">
                    <button 
                      onClick={handleTestEmailConfig}
                      className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 flex items-center gap-2"
                    >
                      <Mail className="w-4 h-4" />
                      Test Email Configuration
                    </button>
                  </div>
                </div>

                {/* Email Verification Settings */}
                <div className="card p-6">
                  <h3 className="text-xl font-semibold text-white mb-4">Email Verification Settings</h3>
                  <div className="space-y-6">
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-lg font-medium text-white">Require Email Verification</h4>
                        <p className="text-dark-300 text-sm mt-1">
                          When enabled, new users must verify their email before they can login.
                        </p>
                      </div>
                      <button
                        onClick={handleToggleEmailVerification}
                        disabled={isTogglingEmailVerification}
                        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                          settings.emailSettings.requireEmailVerification ? 'bg-blue-500' : 'bg-gray-600'
                        } ${isTogglingEmailVerification ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                      >
                        <span
                          className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                            settings.emailSettings.requireEmailVerification ? 'translate-x-6' : 'translate-x-1'
                          }`}
                        />
                        {isTogglingEmailVerification && (
                          <div className="absolute inset-0 flex items-center justify-center">
                            <div className="w-3 h-3 border border-white border-t-transparent rounded-full animate-spin"></div>
                          </div>
                        )}
                      </button>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div>
                        <label className="block text-dark-200 text-sm font-medium mb-2">
                          Verification Link Expiry (Hours)
                        </label>
                        <input
                          type="number"
                          value={settings.emailSettings.verificationExpiry}
                          onChange={(e) => setSettings(prev => ({
                            ...prev,
                            emailSettings: { ...prev.emailSettings, verificationExpiry: parseInt(e.target.value) }
                          }))}
                          className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                          min="1"
                          max="168"
                        />
                        <p className="text-dark-400 text-xs mt-1">How long verification links remain valid (1-168 hours)</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Content Management */}
            {activeTab === 'settings_content' && (
              <div className="space-y-6">
                <div className="card p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-xl font-semibold text-white">Frontend Content Management</h3>
                    <div className="flex gap-3">
                      <button 
                        onClick={() => window.location.reload()}
                        className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 flex items-center gap-2"
                      >
                        <RefreshCw className="w-4 h-4" />
                        Refresh Frontend
                      </button>
                      <button 
                        onClick={handleSaveContent}
                        className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 flex items-center gap-2"
                      >
                        <FileText className="w-4 h-4" />
                        Save Content
                      </button>
                    </div>
                  </div>
                  
                  {/* Homepage Hero Section */}
                  <div className="mb-8">
                    <h4 className="text-lg font-medium text-white mb-4">Homepage Hero Section</h4>
                    <div className="space-y-4">
                      <div>
                        <label className="block text-dark-200 text-sm font-medium mb-2">Hero Title</label>
                        <input
                          type="text"
                          value={contentSections.homepage?.hero?.title || ''}
                          onChange={(e) => setContentSections(prev => ({
                            ...prev,
                            homepage: {
                              ...prev.homepage,
                              hero: { ...prev.homepage.hero, title: e.target.value }
                            }
                          }))}
                          className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-dark-200 text-sm font-medium mb-2">Hero Subtitle</label>
                        <input
                          type="text"
                          value={contentSections.homepage?.hero?.subtitle || ''}
                          onChange={(e) => setContentSections(prev => ({
                            ...prev,
                            homepage: {
                              ...prev.homepage,
                              hero: { ...prev.homepage.hero, subtitle: e.target.value }
                            }
                          }))}
                          className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-dark-200 text-sm font-medium mb-2">CTA Button Text</label>
                        <input
                          type="text"
                          value={contentSections.homepage?.hero?.ctaText || ''}
                          onChange={(e) => setContentSections(prev => ({
                            ...prev,
                            homepage: {
                              ...prev.homepage,
                              hero: { ...prev.homepage.hero, ctaText: e.target.value }
                            }
                          }))}
                          className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Features Section */}
                  <div className="mb-8">
                    <h4 className="text-lg font-medium text-white mb-4">Features Section</h4>
                    <div className="space-y-4">
                      {(contentSections.homepage?.features || []).map((feature, index) => (
                        <div key={index} className="p-4 bg-dark-700 rounded-lg">
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div>
                              <label className="block text-dark-200 text-sm font-medium mb-2">Feature {index + 1} Title</label>
                              <input
                                type="text"
                                value={feature.title}
                                onChange={(e) => {
                                  const newFeatures = [...(contentSections.homepage?.features || [])];
                                  newFeatures[index].title = e.target.value;
                                  setContentSections(prev => ({
                                    ...prev,
                                    homepage: { ...prev.homepage, features: newFeatures }
                                  }));
                                }}
                                className="w-full p-3 bg-dark-800 border border-dark-600 rounded-lg text-white"
                              />
                            </div>
                            <div>
                              <label className="block text-dark-200 text-sm font-medium mb-2">Description</label>
                              <input
                                type="text"
                                value={feature.description}
                                onChange={(e) => {
                                  const newFeatures = [...(contentSections.homepage?.features || [])];
                                  newFeatures[index].description = e.target.value;
                                  setContentSections(prev => ({
                                    ...prev,
                                    homepage: { ...prev.homepage, features: newFeatures }
                                  }));
                                }}
                                className="w-full p-3 bg-dark-800 border border-dark-600 rounded-lg text-white"
                              />
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                                     {/* Demo Video Section */}
                   <div className="mb-8">
                     <h4 className="text-lg font-medium text-white mb-4">Demo Video Section</h4>
                     <div className="space-y-4">
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">Video URL (YouTube Embed)</label>
                         <input
                           type="text"
                           value={contentSections.demo?.videoUrl || ''}
                           onChange={(e) => setContentSections(prev => ({
                             ...prev,
                             demo: { ...prev.demo, videoUrl: e.target.value }
                           }))}
                           className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                           placeholder="https://www.youtube.com/embed/VIDEO_ID"
                         />
                         <p className="text-dark-400 text-sm mt-1">
                           Use YouTube embed URL format: https://www.youtube.com/embed/VIDEO_ID
                         </p>
                       </div>
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">Video Title</label>
                         <input
                           type="text"
                           value={contentSections.demo?.title || ''}
                           onChange={(e) => setContentSections(prev => ({
                             ...prev,
                             demo: { ...prev.demo, title: e.target.value }
                           }))}
                           className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                         />
                       </div>
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">Video Description</label>
                         <textarea
                           value={contentSections.demo?.description || ''}
                           onChange={(e) => setContentSections(prev => ({
                             ...prev,
                             demo: { ...prev.demo, description: e.target.value }
                           }))}
                           rows="3"
                           className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                         />
                       </div>
                       {/* Video Preview */}
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">Video Preview</label>
                         <div className="relative w-full h-0 pb-[56.25%] bg-dark-700 rounded-lg overflow-hidden">
                           <iframe
                             src={contentSections.demo?.videoUrl || ''}
                             title={contentSections.demo?.title || 'Demo Video'}
                             className="absolute top-0 left-0 w-full h-full"
                             frameBorder="0"
                             allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                             allowFullScreen
                           ></iframe>
                         </div>
                       </div>
                     </div>
                   </div>

                   {/* About Section */}
                   <div>
                     <h4 className="text-lg font-medium text-white mb-4">About Section</h4>
                     <div className="space-y-4">
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">About Title</label>
                         <input
                           type="text"
                           value={contentSections.about?.title || ''}
                           onChange={(e) => setContentSections(prev => ({
                             ...prev,
                             about: { ...prev.about, title: e.target.value }
                           }))}
                           className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                         />
                       </div>
                       <div>
                         <label className="block text-dark-200 text-sm font-medium mb-2">About Content</label>
                         <textarea
                           value={contentSections.about?.content || ''}
                           onChange={(e) => setContentSections(prev => ({
                             ...prev,
                             about: { ...prev.about, content: e.target.value }
                           }))}
                           rows="4"
                           className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                         />
                       </div>
                     </div>
                   </div>
                </div>
              </div>
            )}

            {/* Security Settings */}
            {activeTab === 'settings_security' && (
              <div className="space-y-6">
                <div className="card p-6">
                  <h3 className="text-xl font-semibold text-white mb-4">Security Configuration</h3>
                  <div className="space-y-6">
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">Two-Factor Authentication</h4>
                        <p className="text-dark-300 text-sm">Require 2FA for admin accounts</p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input type="checkbox" className="sr-only peer" />
                        <div className="w-11 h-6 bg-dark-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-500"></div>
                      </label>
                    </div>
                    
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">Session Timeout</h4>
                        <p className="text-dark-300 text-sm">Auto-logout after inactivity</p>
                      </div>
                      <select className="p-2 bg-dark-600 border border-dark-500 rounded-lg text-white">
                        <option>30 minutes</option>
                        <option>1 hour</option>
                        <option>2 hours</option>
                        <option>4 hours</option>
                      </select>
                    </div>
                    
                    <div className="flex items-center justify-between p-4 bg-dark-700 rounded-lg">
                      <div>
                        <h4 className="text-white font-medium">API Rate Limiting</h4>
                        <p className="text-dark-300 text-sm">Limit API requests per minute</p>
                      </div>
                      <input
                        type="number"
                        defaultValue="100"
                        className="w-20 p-2 bg-dark-600 border border-dark-500 rounded-lg text-white text-center"
                      />
                    </div>
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        )}
      </div>

      {/* User Details Modal */}
      {showUserDetailsModal && selectedUserDetails && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-dark-800 rounded-lg shadow-xl w-full max-w-2xl">
            <div className="flex items-center justify-between p-6 border-b border-dark-700">
              <h3 className="text-xl font-bold text-white">User Details</h3>
              <button 
                onClick={() => setShowUserDetailsModal(false)} 
                className="p-2 text-dark-300 hover:text-white transition-colors"
              >
                ×
              </button>
            </div>
            
            <div className="p-6 space-y-6">
              {/* User Profile Section */}
              <div className="flex items-center gap-4">
                <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full flex items-center justify-center">
                  <span className="text-white text-xl font-bold">
                    {(selectedUserDetails.username || selectedUserDetails.email || 'U')?.charAt(0).toUpperCase()}
                  </span>
                </div>
                <div>
                  <h4 className="text-xl font-bold text-white">{selectedUserDetails.full_name || selectedUserDetails.username || selectedUserDetails.email || 'Unknown User'}</h4>
                  <p className="text-dark-400">@{selectedUserDetails.username || 'no-username'}</p>
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                    selectedUserDetails.is_active 
                      ? 'bg-green-500/20 text-green-400 border border-green-500/30'
                      : 'bg-red-500/20 text-red-400 border border-red-500/30'
                  }`}>
                    {selectedUserDetails.is_active ? 'Active' : 'Blocked'}
                  </span>
                </div>
              </div>

              {/* User Information Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Email Address</h5>
                  <p className="text-white">{selectedUserDetails.email || 'No email'}</p>
                </div>
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Username</h5>
                  <p className="text-white">{selectedUserDetails.username || 'No username'}</p>
                </div>
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Full Name</h5>
                  <p className="text-white">{selectedUserDetails.full_name || 'Not provided'}</p>
                </div>
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Account Status</h5>
                  <p className={`font-medium ${selectedUserDetails.is_active ? 'text-green-400' : 'text-red-400'}`}>
                    {selectedUserDetails.is_active ? 'Active' : 'Blocked'}
                  </p>
                </div>
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Member Since</h5>
                  <p className="text-white">{selectedUserDetails.created_at ? new Date(selectedUserDetails.created_at).toLocaleDateString() : 'Unknown'}</p>
                </div>
                <div className="bg-dark-700 p-4 rounded-lg">
                  <h5 className="text-dark-300 text-sm font-medium mb-2">Last Updated</h5>
                  <p className="text-white">{(selectedUserDetails.updated_at || selectedUserDetails.created_at) ? new Date(selectedUserDetails.updated_at || selectedUserDetails.created_at).toLocaleDateString() : 'Unknown'}</p>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 pt-4 border-t border-dark-700">
                <button
                  onClick={() => handleUserAction(selectedUserDetails.id, selectedUserDetails.is_active ? 'block' : 'unblock')}
                  className={`px-4 py-2 rounded-lg transition-colors flex items-center gap-2 ${
                    selectedUserDetails.is_active
                      ? 'bg-red-500 text-white hover:bg-red-600'
                      : 'bg-green-500 text-white hover:bg-green-600'
                  }`}
                >
                  {selectedUserDetails.is_active ? <Lock className="w-4 h-4" /> : <Unlock className="w-4 h-4" />}
                  {selectedUserDetails.is_active ? 'Block User' : 'Unblock User'}
                </button>
                <button
                  onClick={() => {
                    setEmailForm(prev => ({ ...prev, recipients: selectedUserDetails.email }));
                    setShowUserDetailsModal(false);
                    setShowEmailModal(true);
                  }}
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2"
                >
                  <Mail className="w-4 h-4" />
                  Send Email
                </button>
                <button
                  onClick={() => setShowUserDetailsModal(false)}
                  className="px-4 py-2 bg-dark-600 text-white rounded-lg hover:bg-dark-500 transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Email Modal */}
      {showEmailModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-dark-800 rounded-lg shadow-xl w-full max-w-2xl">
            <div className="flex items-center justify-between p-6 border-b border-dark-700">
              <h3 className="text-xl font-bold text-white">Send Email</h3>
              <button 
                onClick={() => setShowEmailModal(false)} 
                className="p-2 text-dark-300 hover:text-white transition-colors"
              >
                ×
              </button>
            </div>
            
            <form onSubmit={handleEmailSend} className="p-6 space-y-4">
              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Recipients</label>
                <input
                  type="text"
                  value={emailForm.recipients}
                  onChange={(e) => setEmailForm(prev => ({ ...prev, recipients: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                  placeholder="Enter recipient emails (comma separated) or 'all' for all users"
                  required
                />
                <p className="text-dark-400 text-sm mt-1">
                  {selectedUsers.length > 0 
                    ? `Selected ${selectedUsers.length} user(s)`
                    : emailForm.recipients === 'all' 
                      ? 'Will send to all users'
                      : 'Enter specific email addresses'
                  }
                </p>
              </div>

              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Subject</label>
                <input
                  type="text"
                  value={emailForm.subject}
                  onChange={(e) => setEmailForm(prev => ({ ...prev, subject: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                  placeholder="Enter email subject"
                  required
                />
              </div>

              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Message</label>
                <textarea
                  value={emailForm.message}
                  onChange={(e) => setEmailForm(prev => ({ ...prev, message: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                  rows="6"
                  placeholder="Enter your message..."
                  required
                />
              </div>

              <div className="flex justify-end gap-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowEmailModal(false)}
                  className="px-6 py-2 border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-6 py-2 bg-blue-500 text-white hover:bg-blue-600 rounded-lg transition-colors flex items-center gap-2"
                >
                  <Send className="w-4 h-4" />
                  Send Email
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Email Template Edit Modal */}
      {showTemplateModal && editingTemplate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-dark-800 rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-6 border-b border-dark-700">
              <h3 className="text-xl font-bold text-white">Edit Email Template: {editingTemplate.name}</h3>
              <button 
                onClick={() => setShowTemplateModal(false)} 
                className="p-2 text-dark-300 hover:text-white transition-colors"
              >
                ×
              </button>
            </div>
            
            <div className="p-6 space-y-4">
              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Template Name</label>
                <input
                  type="text"
                  value={editingTemplate.name}
                  onChange={(e) => setEditingTemplate(prev => ({ ...prev, name: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                />
              </div>

              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Subject</label>
                <input
                  type="text"
                  value={editingTemplate.subject}
                  onChange={(e) => setEditingTemplate(prev => ({ ...prev, subject: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                />
              </div>

              <div>
                <label className="block text-dark-200 text-sm font-medium mb-2">Email Content</label>
                <textarea
                  value={editingTemplate.content}
                  onChange={(e) => setEditingTemplate(prev => ({ ...prev, content: e.target.value }))}
                  className="w-full p-3 bg-dark-700 border border-dark-600 rounded-lg text-white"
                  rows="12"
                />
                                 <p className="text-dark-400 text-sm mt-2">
                   Available variables: {'{{user_name}}'}, {'{{interview_date}}'}, {'{{interview_time}}'}, {'{{interview_score}}'}, {'{{resume_score}}'}, {'{{confidence_level}}'}, {'{{verification_link}}'}
                 </p>
              </div>

              <div className="flex items-center gap-4">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={editingTemplate.isActive}
                    onChange={(e) => setEditingTemplate(prev => ({ ...prev, isActive: e.target.checked }))}
                    className="w-4 h-4 text-blue-500 bg-dark-600 border-dark-500 rounded focus:ring-blue-500"
                  />
                  <span className="text-dark-200 text-sm">Active Template</span>
                </label>
              </div>

              <div className="flex justify-end gap-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowTemplateModal(false)}
                  className="px-6 py-2 border border-dark-600 text-dark-300 hover:text-white hover:border-dark-500 rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={handleSaveTemplate}
                  className="px-6 py-2 bg-green-500 text-white hover:bg-green-600 rounded-lg transition-colors flex items-center gap-2"
                >
                  <Edit className="w-4 h-4" />
                  Save Template
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminDashboard;
