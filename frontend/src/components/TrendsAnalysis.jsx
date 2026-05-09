import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  TrendingUp,
  TrendingDown,
  Activity,
  AlertTriangle,
  Target,
  Zap,
  CheckCircle,
  Clock
} from 'lucide-react';
import trendsService from '../services/trendsService';
import toast from 'react-hot-toast';

const TrendsAnalysis = () => {
  const [trendsData, setTrendsData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [showDetailedChart, setShowDetailedChart] = useState(false);

  useEffect(() => {
    fetchTrendsData();
  }, []);

  const fetchTrendsData = async () => {
    try {
      setIsLoading(true);
      const data = await trendsService.getTrendsAnalysis();
      setTrendsData(data);
    } catch (error) {
      console.error('Error fetching trends:', error);
      toast.error('Failed to load trends analysis');
    } finally {
      setIsLoading(false);
    }
  };

  const getTrendIcon = (direction) => {
    const config = trendsService.getTrendIcon(direction);
    const iconMap = {
      'TrendingUp': <TrendingUp className={`w-6 h-6 ${config.color}`} />,
      'TrendingDown': <TrendingDown className={`w-6 h-6 ${config.color}`} />,
      'Activity': <Activity className={`w-6 h-6 ${config.color}`} />,
      'AlertTriangle': <AlertTriangle className={`w-6 h-6 ${config.color}`} />
    };
    return iconMap[config.icon];
  };

  const getStrengthColor = (strength) => {
    return trendsService.getStrengthColor(strength);
  };

  if (isLoading) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="card p-6 mb-8"
      >
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
        </div>
      </motion.div>
    );
  }

  if (!trendsData) {
    return null;
  }

  const config = trendsService.getTrendIcon(trendsData.trend_direction);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="mb-8"
    >
      <div className="card p-6 relative overflow-hidden">
        {/* Background decoration */}
        <div className="absolute top-0 right-0 w-40 h-40 bg-gradient-to-br from-primary-500/20 to-secondary-500/20 rounded-full blur-3xl"></div>

        <div className="relative z-10">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <Zap className="w-6 h-6 text-secondary-400" />
              <h3 className="text-2xl font-bold text-white">Performance Trends</h3>
            </div>
            <button
              onClick={fetchTrendsData}
              className="px-3 py-1 text-sm bg-dark-700 hover:bg-dark-600 text-dark-300 rounded-lg transition-colors"
            >
              Refresh
            </button>
          </div>

          {/* Main Trend Display */}
          <div className="mb-6">
            <div className={`${config.bgColor} border border-dark-600 rounded-lg p-6`}>
              <div className="flex items-center gap-4 mb-4">
                {getTrendIcon(trendsData.trend_direction)}
                <div>
                  <h4 className="text-white font-bold text-lg">
                    {trendsData.trend_direction}
                  </h4>
                  <p className={`text-sm ${config.color}`}>
                    {config.label}
                  </p>
                </div>
              </div>

              {/* Strength Badge */}
              <div className="flex items-center gap-2">
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStrengthColor(trendsData.trend_strength)}`}>
                  {trendsData.trend_strength} Trend
                </span>
                <span className="text-dark-400 text-sm">
                  ({trendsData.metrics.total_interviews} interviews)
                </span>
              </div>
            </div>
          </div>

          {/* Summary Text */}
          <div className="bg-dark-700/30 border border-dark-600 rounded-lg p-4 mb-6">
            <p className="text-dark-200 leading-relaxed">
              {trendsData.summary}
            </p>
          </div>

          {/* Metrics Grid */}
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <div className="bg-dark-700/50 p-4 rounded-lg">
              <div className="text-dark-400 text-sm mb-1">Latest Score</div>
              <div className="text-2xl font-bold text-white">
                {trendsData.metrics.latest_score.toFixed(0)}
              </div>
              <div className="text-xs text-dark-400 mt-1">out of 100</div>
            </div>

            <div className="bg-dark-700/50 p-4 rounded-lg">
              <div className="text-dark-400 text-sm mb-1">Average Score</div>
              <div className="text-2xl font-bold text-white">
                {trendsData.metrics.average_score.toFixed(0)}
              </div>
              <div className="text-xs text-dark-400 mt-1">across all interviews</div>
            </div>

            <div className="bg-dark-700/50 p-4 rounded-lg">
              <div className="text-dark-400 text-sm mb-1">Highest Score</div>
              <div className="text-2xl font-bold text-green-400">
                {trendsData.metrics.highest_score.toFixed(0)}
              </div>
              <div className="text-xs text-dark-400 mt-1">best performance</div>
            </div>

            <div className="bg-dark-700/50 p-4 rounded-lg">
              <div className="text-dark-400 text-sm mb-1">Lowest Score</div>
              <div className="text-2xl font-bold text-orange-400">
                {trendsData.metrics.lowest_score.toFixed(0)}
              </div>
              <div className="text-xs text-dark-400 mt-1">area to improve</div>
            </div>
          </div>

          {/* Improving Areas and Weak Areas */}
          <div className="grid md:grid-cols-2 gap-6">
            {/* Improving Areas */}
            <div className="bg-dark-700/30 border border-dark-600 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-4">
                <TrendingUp className="w-5 h-5 text-green-400" />
                <h4 className="text-white font-semibold">Improving Areas</h4>
              </div>
              {trendsData.improving_areas && trendsData.improving_areas.length > 0 ? (
                <div className="space-y-3">
                  {trendsData.improving_areas.map((area, idx) => (
                    <motion.div
                      key={idx}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.1 }}
                      className="bg-dark-800/50 p-3 rounded-lg border border-green-500/30"
                    >
                      <div className="flex items-start justify-between mb-1">
                        <span className="text-dark-200 font-medium">{area.area}</span>
                        <span className="text-green-400 text-sm font-bold">
                          +{area.improvement_percentage}%
                        </span>
                      </div>
                      <div className="text-xs text-dark-400">
                        {area.previous_score.toFixed(0)} → {area.current_score.toFixed(0)}
                      </div>
                    </motion.div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-4">
                  <p className="text-dark-400 text-sm">Complete another interview to see improvements</p>
                </div>
              )}
            </div>

            {/* Weak Areas */}
            <div className="bg-dark-700/30 border border-dark-600 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-4">
                <Target className="w-5 h-5 text-orange-400" />
                <h4 className="text-white font-semibold">Focus Areas</h4>
              </div>
              {trendsData.weak_areas && trendsData.weak_areas.length > 0 ? (
                <div className="space-y-3">
                  {trendsData.weak_areas.map((area, idx) => (
                    <motion.div
                      key={idx}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.1 }}
                      className="bg-dark-800/50 p-3 rounded-lg border border-orange-500/30"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <span className="text-dark-200 font-medium">{area.area}</span>
                        <span className="text-orange-400 text-sm font-bold">
                          {area.current_score.toFixed(0)}/100
                        </span>
                      </div>
                      <p className="text-xs text-dark-400">
                        💡 {area.recommendation}
                      </p>
                    </motion.div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-4">
                  <p className="text-dark-400 text-sm">No data available yet</p>
                </div>
              )}
            </div>
          </div>

          {/* Interview History */}
          {trendsData.interview_history && trendsData.interview_history.length > 0 && (
            <div className="mt-6 border-t border-dark-600 pt-6">
              <h4 className="text-white font-semibold mb-4 flex items-center gap-2">
                <Clock className="w-5 h-5 text-secondary-400" />
                Recent Interviews
              </h4>
              <div className="space-y-2">
                {trendsData.interview_history.map((interview, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-3 bg-dark-700/30 rounded-lg"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <CheckCircle className="w-4 h-4 text-green-400" />
                        <span className="text-dark-200 text-sm">
                          {interview.type} - {interview.difficulty}
                        </span>
                      </div>
                      <div className="text-xs text-dark-400 ml-6">
                        {interview.date ? new Date(interview.date).toLocaleDateString() : 'N/A'}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="font-bold text-white">
                        {interview.score ? interview.score.toFixed(0) : '—'}%
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
};

export default TrendsAnalysis;
