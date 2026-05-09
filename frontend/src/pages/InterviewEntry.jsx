



import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Brain, Zap, CheckCircle, AlertCircle, Play, ArrowLeft } from 'lucide-react';
import api from '../api/axios';
import toast from 'react-hot-toast';
import { useAuth } from '../context/AuthContext';

const InterviewEntry = () => {
  const navigate = useNavigate();
  const { sessionId } = useAuth();
  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        if (!sessionId) {
          navigate('/login');
          return;
        }

        // Get cached analysis result (no re-analysis)
        const response = await api.get('/resumes/latest-analysis');
        
        if (response.data && response.data.data) {
          const data = response.data.data;
          
          if (!data.has_analysis) {
            // No analysis found - redirect to upload
            navigate('/resume');
            return;
          }
          
          setAnalysisData(data);
        } else {
          setError('Failed to load analysis data');
        }
      } catch (err) {
        console.error('Error fetching analysis:', err);
        if (err.response?.status === 401) {
          navigate('/login');
        } else {
          setError('Failed to load analysis');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchAnalysis();
  }, [sessionId, navigate]);

  const handleStartInterview = async () => {
    try {
      if (!analysisData || !analysisData.eligible) {
        toast.error('You are not eligible for the interview yet.');
        return;
      }

      setLoading(true);
      
      // Call the interview start endpoint
      const response = await api.post('/interview/start');
      
      if (response.data && response.data.data) {
        const interviewData = response.data.data;
        toast.success('Interview starting...');
        
        // Navigate to interview page with data
        navigate('/ai-interview', {
          state: {
            interviewData,
            questions: interviewData.questions,
            totalQuestions: interviewData.total_questions,
            jobRole: interviewData.job_role
          }
        });
      }
    } catch (err) {
      console.error('Error starting interview:', err);
      
      if (err.response?.status === 403) {
        toast.error('You need at least 60% resume score to take the interview');
      } else if (err.response?.status === 401) {
        navigate('/login');
      } else {
        toast.error('Failed to start interview. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleUploadNew = () => {
    navigate('/resume');
  };

  const handleBackToDashboard = () => {
    navigate('/dashboard');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
          className="w-16 h-16 border-4 border-primary-500 border-t-transparent rounded-full"
        />
      </div>
    );
  }

  if (error || !analysisData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 p-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="card max-w-md w-full p-8 text-center"
        >
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-white mb-2">Oops!</h2>
          <p className="text-gray-400 mb-6">{error || 'Failed to load analysis data'}</p>
          <button
            onClick={handleBackToDashboard}
            className="px-6 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition"
          >
            Back to Dashboard
          </button>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-900 via-dark-800 to-dark-900 p-4 sm:p-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-2xl mx-auto mb-8"
      >
        <button
          onClick={handleBackToDashboard}
          className="flex items-center gap-2 text-primary-400 hover:text-primary-300 transition mb-6"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Dashboard
        </button>
        <h1 className="text-4xl sm:text-5xl font-bold text-white mb-2">Resume Analysis Complete</h1>
        <p className="text-gray-400 text-lg">Your resume for <span className="text-primary-400 font-semibold">{analysisData.job_role}</span> has been analyzed</p>
      </motion.div>

      <div className="max-w-2xl mx-auto space-y-6">
        {/* Score Card */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1 }}
          className="card p-8 border-2 border-primary-500/30"
        >
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-4">
              <div className="w-20 h-20 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center">
                <Brain className="w-10 h-10 text-white" />
              </div>
              <div>
                <p className="text-gray-400 text-sm">Resume Score</p>
                <h2 className="text-5xl font-bold text-white">{analysisData.overall_score}%</h2>
              </div>
            </div>
            {analysisData.eligible ? (
              <CheckCircle className="w-12 h-12 text-green-500" />
            ) : (
              <AlertCircle className="w-12 h-12 text-yellow-500" />
            )}
          </div>

          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-400">Required Score</span>
              <span className="text-white font-semibold">{analysisData.required_score}%</span>
            </div>
            <div className="w-full bg-dark-700 rounded-full h-2 overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${(analysisData.overall_score / 100) * 100}%` }}
                transition={{ duration: 1, delay: 0.3 }}
                className={`h-full ${
                  analysisData.eligible
                    ? 'bg-gradient-to-r from-green-500 to-green-600'
                    : 'bg-gradient-to-r from-yellow-500 to-yellow-600'
                }`}
              />
            </div>
          </div>

          <div className="mt-6 p-4 bg-dark-800/50 rounded-lg border border-primary-500/20">
            <p className={`text-center font-semibold ${analysisData.eligible ? 'text-green-400' : 'text-yellow-400'}`}>
              {analysisData.message}
            </p>
          </div>
        </motion.div>

        {/* Interview Button */}
        {analysisData.eligible && (
          <motion.button
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            onClick={handleStartInterview}
            disabled={loading}
            className="w-full p-6 bg-gradient-to-r from-primary-500 to-primary-600 text-white rounded-lg font-bold text-lg hover:from-primary-600 hover:to-primary-700 transition transform hover:scale-105 disabled:opacity-50 flex items-center justify-center gap-3"
          >
            <Play className="w-6 h-6" />
            Start AI Interview
          </motion.button>
        )}

        {/* Upload New Resume Button */}
        {analysisData.eligible && (
          <motion.button
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
            onClick={handleUploadNew}
            className="w-full p-4 border-2 border-primary-500/50 text-primary-400 rounded-lg font-semibold hover:border-primary-500 hover:bg-primary-500/10 transition"
          >
            Upload Different Resume
          </motion.button>
        )}

        {/* Not Eligible Message */}
        {!analysisData.eligible && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="card p-6 border-l-4 border-yellow-500"
          >
            <h3 className="text-yellow-400 font-bold mb-2">Not Eligible Yet</h3>
            <p className="text-gray-400 mb-4">
              Your resume scored {analysisData.overall_score}% but you need at least {analysisData.required_score}% to take the interview.
            </p>
            <button
              onClick={handleUploadNew}
              className="px-6 py-2 bg-yellow-500/20 text-yellow-400 rounded-lg hover:bg-yellow-500/30 transition"
            >
              Upload Improved Resume
            </button>
          </motion.div>
        )}

        {/* Info Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="card p-6 bg-dark-800/50"
        >
          <div className="flex gap-3 mb-4">
            <Zap className="w-5 h-5 text-primary-400 flex-shrink-0" />
            <div>
              <h4 className="text-white font-semibold mb-2">Interview Details</h4>
              <ul className="text-gray-400 text-sm space-y-1">
                <li>• Role: {analysisData.job_role}</li>
                <li>• Duration: 15-20 minutes</li>
                <li>• Questions: Personalized based on your resume</li>
                <li>• Format: AI-powered interactive interview</li>
              </ul>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default InterviewEntry;
