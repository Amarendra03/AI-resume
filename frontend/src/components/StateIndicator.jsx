import React from 'react';
import { motion } from 'framer-motion';
import { Mic, Sparkles, Loader2, CheckCircle } from 'lucide-react';

const StateIndicator = ({ state }) => {
  const states = {
    listening: {
      icon: Mic,
      label: 'Listening',
      color: 'text-accent-400',
      bgColor: 'bg-accent-500/10',
      borderColor: 'border-accent-500/30'
    },
    recording: {
      icon: Mic,
      label: 'Recording',
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
      borderColor: 'border-green-500/30'
    },
    analyzing: {
      icon: Loader2,
      label: 'Analyzing',
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10',
      borderColor: 'border-purple-500/30'
    },
    complete: {
      icon: CheckCircle,
      label: 'Complete',
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
      borderColor: 'border-blue-500/30'
    }
  };

  const currentState = states[state] || states.listening;
  const Icon = currentState.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`inline-flex items-center gap-2 px-4 py-2 rounded-full border ${currentState.bgColor} ${currentState.borderColor}`}
    >
      <motion.div
        animate={state === 'analyzing' ? { rotate: 360 } : {}}
        transition={{ duration: 1, repeat: state === 'analyzing' ? Infinity : 0, ease: 'linear' }}
      >
        <Icon className={`w-4 h-4 ${currentState.color}`} />
      </motion.div>
      <span className={`text-sm font-medium ${currentState.color}`}>
        {currentState.label}
      </span>
      {(state === 'recording' || state === 'listening') && (
        <motion.div
          className={`w-2 h-2 rounded-full ${currentState.color.replace('text-', 'bg-')}`}
          animate={{ opacity: [1, 0.3, 1] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        />
      )}
    </motion.div>
  );
};

export default StateIndicator;
