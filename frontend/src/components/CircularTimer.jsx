import React from 'react';
import { motion } from 'framer-motion';

const CircularTimer = ({ currentTime, maxTime = 40, isActive }) => {
  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const progress = Math.max(0, Math.min(1, currentTime / maxTime));
  const strokeDashoffset = circumference * (1 - progress);

  const getColor = () => {
    if (currentTime >= maxTime * 0.8) return '#EF4444'; // Red
    if (currentTime >= maxTime * 0.6) return '#F59E0B'; // Orange
    return '#10B981'; // Green
  };

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width="100" height="100" className="transform -rotate-90">
        {/* Background circle */}
        <circle
          cx="50"
          cy="50"
          r={radius}
          stroke="rgba(75, 85, 99, 0.3)"
          strokeWidth="6"
          fill="none"
        />
        {/* Progress circle */}
        <motion.circle
          cx="50"
          cy="50"
          r={radius}
          stroke={getColor()}
          strokeWidth="6"
          fill="none"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ 
            strokeDashoffset: strokeDashoffset,
          }}
          transition={{ duration: 0.5, ease: 'linear' }}
        />
      </svg>
      
      {/* Timer text */}
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <motion.span 
          className="text-2xl font-bold text-white"
          animate={isActive ? { scale: [1, 1.1, 1] } : { scale: 1 }}
          transition={{ duration: 1, repeat: isActive ? Infinity : 0 }}
        >
          {Math.max(0, maxTime - currentTime)}
        </motion.span>
        <span className="text-xs text-gray-400">seconds</span>
      </div>
    </div>
  );
};

export default CircularTimer;
