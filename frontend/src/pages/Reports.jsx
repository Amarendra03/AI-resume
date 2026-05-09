import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  BarChart3, 
  TrendingUp, 
  Calendar, 
  Download, 
  Filter,
  ArrowLeft,
  Eye,
  Star,
  Target,
  Award,
  Clock,
  CheckCircle,
  AlertCircle,
  Brain,
  Camera,
  Users,
  Trophy
} from 'lucide-react';
import { Link } from 'react-router-dom';

const Reports = () => {
  const [selectedPeriod, setSelectedPeriod] = useState('30d');

  const stats = [
    { title: "Total Sessions", value: "24", icon: <Camera className="w-6 h-6" />, change: "+12%", color: "from-blue-500 to-blue-600" },
    { title: "Average Score", value: "89%", icon: <TrendingUp className="w-6 h-6" />, change: "+8%", color: "from-green-500 to-green-600" },
    { title: "Time Practiced", value: "18h", icon: <Clock className="w-6 h-6" />, change: "+15%", color: "from-purple-500 to-purple-600" },
    { title: "Badges Earned", value: "8", icon: <Award className="w-6 h-6" />, change: "+2", color: "from-yellow-500 to-yellow-600" }
  ];

  const recentReports = [
    {
      title: "Technical Interview - System Design",
      date: "2024-01-15",
      score: 92,
      category: "Technical",
      duration: "45 min"
    },
    {
      title: "Behavioral Interview - Leadership",
      date: "2024-01-12",
      score: 88,
      category: "Behavioral",
      duration: "30 min"
    },
    {
      title: "Resume Analysis",
      date: "2024-01-10",
      score: 85,
      category: "Resume",
      duration: "15 min"
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900">
      {/* Header */}
      <header className="bg-dark-800/50 backdrop-blur-sm border-b border-dark-700">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link to="/dashboard">
                <button className="p-2 text-dark-300 hover:text-white transition-colors">
                  <ArrowLeft className="w-6 h-6" />
                </button>
              </Link>
              <div className="w-10 h-10 bg-gradient-to-r from-accent-500 to-primary-500 rounded-lg flex items-center justify-center">
                <BarChart3 className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white">Performance Reports</h1>
            </div>
            
            <button className="btn-outline px-4 py-2 flex items-center gap-2">
              <Download className="w-4 h-4" />
              Export
            </button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Filters */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="mb-8"
        >
          <div className="flex items-center gap-4">
            <Calendar className="w-5 h-5 text-dark-400" />
            <select 
              value={selectedPeriod}
              onChange={(e) => setSelectedPeriod(e.target.value)}
              className="input-field"
            >
              <option value="7d">Last 7 days</option>
              <option value="30d">Last 30 days</option>
              <option value="90d">Last 90 days</option>
              <option value="1y">Last year</option>
            </select>
          </div>
        </motion.div>

        {/* Stats Overview */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {stats.map((stat, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              className="card p-6"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`w-12 h-12 rounded-lg bg-gradient-to-r ${stat.color} flex items-center justify-center text-white`}>
                  {stat.icon}
                </div>
                <span className="text-accent-400 text-sm font-medium">{stat.change}</span>
              </div>
              <h3 className="text-2xl font-bold text-white mb-1">{stat.value}</h3>
              <p className="text-dark-300 text-sm">{stat.title}</p>
            </motion.div>
          ))}
        </div>

        {/* Performance Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="mb-8"
        >
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-white mb-6">Performance Trend</h3>
            
            <div className="space-y-4">
              {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'].map((month, index) => (
                <div key={month} className="flex items-center gap-4">
                  <span className="text-dark-300 w-12 text-sm">{month}</span>
                  <div className="flex-1 bg-dark-700 rounded-full h-3">
                    <div 
                      className="h-3 rounded-full bg-gradient-to-r from-accent-500 to-primary-500 transition-all duration-1000"
                      style={{ width: `${75 + index * 4}%` }}
                    ></div>
                  </div>
                  <span className="text-white font-semibold w-12 text-right">{75 + index * 4}%</span>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Recent Reports */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
        >
          <div className="card p-6">
            <h3 className="text-xl font-semibold text-white mb-6">Recent Reports</h3>
            
            <div className="space-y-4">
              {recentReports.map((report, index) => (
                <div key={index} className="flex items-center gap-4 p-4 rounded-lg bg-dark-700/50">
                  <div className="w-12 h-12 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
                    <Camera className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h4 className="text-white font-medium">{report.title}</h4>
                    <p className="text-dark-400 text-sm">{report.date} • {report.duration}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-white font-semibold">{report.score}%</div>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      report.category === 'Technical' ? 'bg-primary-500/20 text-primary-400' :
                      report.category === 'Behavioral' ? 'bg-secondary-500/20 text-secondary-400' :
                      'bg-accent-500/20 text-accent-400'
                    }`}>
                      {report.category}
                    </span>
                  </div>
                  <button className="p-2 text-dark-300 hover:text-white transition-colors">
                    <Eye className="w-5 h-5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Insights */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="mt-8"
        >
          <div className="grid md:grid-cols-2 gap-6">
            {/* Strengths */}
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                <CheckCircle className="w-5 h-5 text-accent-400" />
                Your Strengths
              </h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Technical Knowledge</span>
                  <span className="text-accent-400 font-semibold">95%</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Communication Skills</span>
                  <span className="text-accent-400 font-semibold">97%</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Problem Solving</span>
                  <span className="text-accent-400 font-semibold">93%</span>
                </div>
              </div>
            </div>

            {/* Areas for Improvement */}
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                <AlertCircle className="w-5 h-5 text-warning-400" />
                Areas for Improvement
              </h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Time Management</span>
                  <span className="text-warning-400 font-semibold">78%</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Stress Management</span>
                  <span className="text-warning-400 font-semibold">82%</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-dark-700/50 rounded-lg">
                  <span className="text-dark-200">Body Language</span>
                  <span className="text-warning-400 font-semibold">85%</span>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Reports;
