import React from 'react';
import { motion } from 'framer-motion';

const MetricRadial = ({ label, value, delay = 0 }) => {
  const radius = 30;
  const circumference = 2 * Math.PI * radius;
  const progress = Math.min(100, Math.max(0, value)) / 100;
  const strokeDashoffset = circumference * (1 - progress);

  const getColor = () => {
    if (value >= 80) return '#10B981'; // Green
    if (value >= 60) return '#F59E0B'; // Orange
    return '#EF4444'; // Red
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ delay, duration: 0.4, type: 'spring' }}
      className="flex flex-col items-center"
    >
      <div className="relative">
        <svg width="80" height="80" className="transform -rotate-90">
          {/* Background circle */}
          <circle
            cx="40"
            cy="40"
            r={radius}
            stroke="rgba(75, 85, 99, 0.2)"
            strokeWidth="6"
            fill="none"
          />
          {/* Progress circle */}
          <motion.circle
            cx="40"
            cy="40"
            r={radius}
            stroke={getColor()}
            strokeWidth="6"
            fill="none"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1, ease: 'easeOut', delay }}
          />
        </svg>
        
        {/* Value */}
        <div className="absolute inset-0 flex items-center justify-center">
          <motion.span
            className="text-lg font-bold text-white"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: delay + 0.5 }}
          >
            {value}
          </motion.span>
        </div>
      </div>
      
      <span className="text-xs text-gray-400 mt-2 text-center">{label}</span>
    </motion.div>
  );
};

const MetricsPanel = ({ metrics, show }) => {
  if (!show) return null;

  const metricsArray = [
    { label: 'Confidence', value: metrics.confidence },
    { label: 'Clarity', value: metrics.clarity },
    { label: 'Eye Contact', value: metrics.eyeContact },
    { label: 'Pace', value: metrics.speechPace },
    { label: 'Tone', value: metrics.voiceTone },
    { label: 'Expression', value: metrics.facialExpressions }
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 20 }}
      className="mt-8 p-6 bg-dark-800/50 backdrop-blur-sm rounded-2xl border border-dark-600"
    >
      <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
        <span className="w-1 h-6 bg-primary-500 rounded-full"></span>
        Performance Metrics
      </h3>
      <div className="grid grid-cols-3 md:grid-cols-6 gap-6">
        {metricsArray.map((metric, index) => (
          <MetricRadial
            key={metric.label}
            label={metric.label}
            value={metric.value}
            delay={index * 0.1}
          />
        ))}
      </div>
    </motion.div>
  );
};

export default MetricsPanel;
