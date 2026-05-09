import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowLeft,
  BarChart3,
  Star,
  Target,
  TrendingUp,
  Clock,
  CheckCircle,
  AlertCircle,
  Brain,
  MessageSquare,
  Award,
  Download,
  RefreshCw,
  Zap,
  Eye,
  Volume2,
  Smile
} from 'lucide-react';
import api from '../api/axios';
import { useAuth } from '../context/AuthContext';

const ScoreRing = ({ score, label, color, size = 100 }) => {
  const radius = (size - 12) / 2;
  const circumference = 2 * Math.PI * radius;
  const progress = (score / 10) * circumference;

  return (
    <div className="flex flex-col items-center gap-2">
      <svg width={size} height={size} className="transform -rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255,255,255,0.1)"
          strokeWidth="6"
          fill="none"
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth="6"
          fill="none"
          strokeLinecap="round"
          initial={{ strokeDasharray: circumference, strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: circumference - progress }}
          transition={{ duration: 1.5, ease: 'easeOut' }}
        />
      </svg>
      <div className="absolute flex flex-col items-center justify-center" style={{ width: size, height: size }}>
        <span className="text-2xl font-bold text-white">{score?.toFixed(1) || '0'}</span>
        <span className="text-xs text-dark-400">/10</span>
      </div>
      <span className="text-sm text-dark-300 mt-1">{label}</span>
    </div>
  );
};

const InterviewReport = () => {
  const { interviewId } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    fetchReport();
  }, [interviewId, isAuthenticated]);

  const fetchReport = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await api.get(`/interview/${interviewId}`);
      setReport(response.data.data || response.data);
    } catch (err) {
      console.error('Failed to fetch report:', err);
      if (err.response?.status === 404) {
        setError('Interview not found. It may have been deleted.');
      } else if (err.response?.status === 403) {
        setError('You are not authorized to view this interview.');
      } else {
        setError('Failed to load interview report. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 8) return '#22c55e';
    if (score >= 6) return '#eab308';
    if (score >= 4) return '#f97316';
    return '#ef4444';
  };

  const getScoreLabel = (score) => {
    if (score >= 8) return 'Excellent';
    if (score >= 6) return 'Good';
    if (score >= 4) return 'Average';
    return 'Needs Improvement';
  };

  const getScoreBadgeClass = (score) => {
    if (score >= 8) return 'bg-green-500/20 text-green-400 border-green-500/30';
    if (score >= 6) return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
    if (score >= 4) return 'bg-orange-500/20 text-orange-400 border-orange-500/30';
    return 'bg-red-500/20 text-red-400 border-red-500/30';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="text-center"
        >
          <RefreshCw className="w-12 h-12 text-accent-400 animate-spin mx-auto mb-4" />
          <p className="text-dark-300 text-lg">Loading interview report...</p>
        </motion.div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-dark-800 rounded-2xl border border-red-500/30 p-8 max-w-md w-full text-center"
        >
          <AlertCircle className="w-16 h-16 text-red-400 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-white mb-2">Error</h2>
          <p className="text-dark-300 mb-6">{error}</p>
          <div className="flex gap-3 justify-center">
            <button onClick={() => navigate('/dashboard')} className="px-6 py-2 bg-dark-700 hover:bg-dark-600 text-white rounded-lg transition-colors">
              Dashboard
            </button>
            <button onClick={fetchReport} className="px-6 py-2 bg-accent-500 hover:bg-accent-600 text-white rounded-lg transition-colors">
              Retry
            </button>
          </div>
        </motion.div>
      </div>
    );
  }

  if (!report) return null;

  const hasAnswers = report.answers && report.answers.length > 0;
  const overallScore = report.overall_score || 0;

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900">
      {/* Header */}
      <header className="bg-dark-800/50 backdrop-blur-sm border-b border-dark-700 sticky top-0 z-10">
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
              <div>
                <h1 className="text-xl font-bold text-white">Interview Report</h1>
                <p className="text-dark-400 text-sm">
                  {report.interview_type?.replace('_', ' ')?.toUpperCase() || 'MIXED'} &middot; {report.difficulty?.toUpperCase() || 'INTERMEDIATE'}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getScoreBadgeClass(overallScore)}`}>
                {getScoreLabel(overallScore)}
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8 max-w-5xl">
        {/* Overall Score Hero */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-gradient-to-br from-dark-800 to-dark-750 rounded-2xl border border-dark-700 p-8 mb-8"
        >
          <div className="flex flex-col md:flex-row items-center gap-8">
            <div className="relative">
              <ScoreRing score={overallScore} label="Overall" color={getScoreColor(overallScore)} size={140} />
            </div>
            <div className="flex-1 text-center md:text-left">
              <h2 className="text-3xl font-bold text-white mb-2">
                {overallScore.toFixed(1)}<span className="text-lg text-dark-400">/10</span>
              </h2>
              <p className="text-dark-300 mb-4">
                {hasAnswers
                  ? `You answered ${report.answers.length} question(s) in this ${report.interview_type || 'mixed'} interview.`
                  : 'No answers were recorded for this interview session.'}
              </p>
              <div className="flex flex-wrap gap-4 justify-center md:justify-start">
                {report.start_time && (
                  <div className="flex items-center gap-2 text-dark-400 text-sm">
                    <Clock className="w-4 h-4" />
                    {new Date(report.start_time).toLocaleDateString()}
                  </div>
                )}
                {report.duration_minutes > 0 && (
                  <div className="flex items-center gap-2 text-dark-400 text-sm">
                    <Clock className="w-4 h-4" />
                    {report.duration_minutes} min
                  </div>
                )}
              </div>
            </div>
          </div>
        </motion.div>

        {/* Score Breakdown */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-dark-800/50 rounded-2xl border border-dark-700 p-6 mb-8"
        >
          <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
            <Target className="w-5 h-5 text-accent-400" />
            Score Breakdown
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {[
              { label: 'Technical', score: report.technical_score || 0, icon: Brain },
              { label: 'Communication', score: report.communication_score || 0, icon: MessageSquare },
              { label: 'Confidence', score: report.confidence_score || 0, icon: Zap },
              { label: 'Body Language', score: report.body_language_score || 0, icon: Eye },
            ].map((item, idx) => (
              <div key={idx} className="text-center">
                <div className="relative inline-flex items-center justify-center mb-3">
                  <ScoreRing score={item.score} label="" color={getScoreColor(item.score)} size={90} />
                </div>
                <div className="flex items-center justify-center gap-1.5 text-sm text-dark-300">
                  <item.icon className="w-4 h-4" />
                  {item.label}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* AI Feedback */}
        {report.ai_feedback && (Object.keys(report.ai_feedback).length > 0) && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8"
          >
            {/* Strengths */}
            {report.ai_feedback.strengths?.length > 0 && (
              <div className="bg-dark-800/50 rounded-2xl border border-green-500/20 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <CheckCircle className="w-5 h-5 text-green-400" />
                  Strengths
                </h3>
                <ul className="space-y-3">
                  {report.ai_feedback.strengths.map((s, i) => (
                    <li key={i} className="flex items-start gap-2 text-dark-300">
                      <Star className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                      {s}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Improvements */}
            {report.ai_feedback.improvements?.length > 0 && (
              <div className="bg-dark-800/50 rounded-2xl border border-yellow-500/20 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-yellow-400" />
                  Areas for Improvement
                </h3>
                <ul className="space-y-3">
                  {report.ai_feedback.improvements.map((s, i) => (
                    <li key={i} className="flex items-start gap-2 text-dark-300">
                      <AlertCircle className="w-4 h-4 text-yellow-400 mt-0.5 flex-shrink-0" />
                      {s}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </motion.div>
        )}

        {/* Improvement Suggestions */}
        {report.improvement_suggestions?.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
            className="bg-dark-800/50 rounded-2xl border border-dark-700 p-6 mb-8"
          >
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
              <Award className="w-5 h-5 text-purple-400" />
              Recommendations
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {report.improvement_suggestions.map((sug, i) => (
                <div key={i} className="flex items-start gap-3 bg-dark-700/50 rounded-lg p-3">
                  <span className="w-6 h-6 rounded-full bg-purple-500/20 text-purple-400 flex items-center justify-center text-xs font-semibold flex-shrink-0">
                    {i + 1}
                  </span>
                  <span className="text-dark-300 text-sm">{sug}</span>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {/* Voice & Expression Analysis */}
        {(report.voice_tone_analysis && Object.keys(report.voice_tone_analysis).length > 0) || 
         (report.facial_expression_analysis && Object.keys(report.facial_expression_analysis).length > 0) ? (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8"
          >
            {report.voice_tone_analysis && Object.keys(report.voice_tone_analysis).length > 0 && (
              <div className="bg-dark-800/50 rounded-2xl border border-dark-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <Volume2 className="w-5 h-5 text-blue-400" />
                  Voice Analysis
                </h3>
                <div className="space-y-3">
                  {report.voice_tone_analysis.clarity != null && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Clarity</span>
                      <span className="text-white font-medium">{report.voice_tone_analysis.clarity}/10</span>
                    </div>
                  )}
                  {report.voice_tone_analysis.pace && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Pace</span>
                      <span className="text-white font-medium capitalize">{report.voice_tone_analysis.pace}</span>
                    </div>
                  )}
                  {report.voice_tone_analysis.confidence_level && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Confidence</span>
                      <span className="text-white font-medium capitalize">{report.voice_tone_analysis.confidence_level}</span>
                    </div>
                  )}
                  {report.voice_tone_analysis.hesitation_count != null && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Hesitations</span>
                      <span className="text-white font-medium">{report.voice_tone_analysis.hesitation_count}</span>
                    </div>
                  )}
                </div>
              </div>
            )}

            {report.facial_expression_analysis && Object.keys(report.facial_expression_analysis).length > 0 && (
              <div className="bg-dark-800/50 rounded-2xl border border-dark-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <Smile className="w-5 h-5 text-pink-400" />
                  Expression Analysis
                </h3>
                <div className="space-y-3">
                  {report.facial_expression_analysis.dominant_emotion && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Dominant Emotion</span>
                      <span className="text-white font-medium capitalize">{report.facial_expression_analysis.dominant_emotion}</span>
                    </div>
                  )}
                  {report.facial_expression_analysis.eye_contact_score != null && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Eye Contact</span>
                      <span className="text-white font-medium">{report.facial_expression_analysis.eye_contact_score}/10</span>
                    </div>
                  )}
                  {report.facial_expression_analysis.engagement_level && (
                    <div className="flex justify-between items-center">
                      <span className="text-dark-400 text-sm">Engagement</span>
                      <span className="text-white font-medium capitalize">{report.facial_expression_analysis.engagement_level}</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </motion.div>
        ) : null}

        {/* Q&A Breakdown */}
        {hasAnswers && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.35 }}
            className="bg-dark-800/50 rounded-2xl border border-dark-700 p-6 mb-8"
          >
            <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-accent-400" />
              Questions & Answers ({report.answers.length})
            </h3>
            <div className="space-y-4">
              {report.answers.map((qa, idx) => (
                <div key={idx} className="bg-dark-700/50 rounded-xl p-4 border border-dark-600/50">
                  <div className="flex items-start gap-3 mb-3">
                    <span className="w-7 h-7 rounded-full bg-accent-500/20 text-accent-400 flex items-center justify-center text-xs font-bold flex-shrink-0">
                      Q{idx + 1}
                    </span>
                    <p className="text-white font-medium text-sm">{qa.question || `Question ${idx + 1}`}</p>
                  </div>
                  <div className="ml-10">
                    <p className="text-dark-300 text-sm leading-relaxed">
                      {qa.answer || qa.response || <span className="italic text-dark-500">No answer provided</span>}
                    </p>
                    {qa.confidence_score && (
                      <div className="mt-2 flex items-center gap-2">
                        <span className="text-xs text-dark-500">Confidence:</span>
                        <span className="text-xs font-medium" style={{ color: getScoreColor(qa.confidence_score) }}>
                          {qa.confidence_score}/10
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {/* No Answers Message */}
        {!hasAnswers && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-dark-800/50 rounded-2xl border border-yellow-500/20 p-8 mb-8 text-center"
          >
            <AlertCircle className="w-12 h-12 text-yellow-400 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-white mb-2">No Answers Recorded</h3>
            <p className="text-dark-300 mb-6">
              This interview was submitted without any answers. Take another interview to get a detailed performance analysis.
            </p>
            <Link to="/interview-entry">
              <button className="px-6 py-3 bg-gradient-to-r from-accent-500 to-primary-500 text-white font-semibold rounded-lg hover:opacity-90 transition-opacity">
                Start New Interview
              </button>
            </Link>
          </motion.div>
        )}

        {/* Action Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="flex flex-wrap gap-4 justify-center"
        >
          <Link to="/dashboard">
            <button className="px-6 py-3 bg-dark-700 hover:bg-dark-600 text-white rounded-lg transition-colors flex items-center gap-2">
              <ArrowLeft className="w-4 h-4" />
              Back to Dashboard
            </button>
          </Link>
          <Link to="/interview-entry">
            <button className="px-6 py-3 bg-gradient-to-r from-accent-500 to-primary-500 text-white font-semibold rounded-lg hover:opacity-90 transition-opacity flex items-center gap-2">
              <RefreshCw className="w-4 h-4" />
              New Interview
            </button>
          </Link>
        </motion.div>
      </main>
    </div>
  );
};

export default InterviewReport;
