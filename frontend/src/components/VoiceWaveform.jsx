import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';

const VoiceWaveform = ({ isRecording, isSpeaking, isAISpeaking }) => {
  const bars = 40;
  
  const getWaveColor = () => {
    if (isAISpeaking) return '#8B5CF6'; // Purple for AI
    if (isRecording || isSpeaking) return '#10B981'; // Green for user
    return '#6B7280'; // Gray idle
  };

  const getAnimationVariants = () => {
    if (isAISpeaking || isRecording || isSpeaking) {
      // Active waveform
      return {
        animate: {
          scaleY: [0.3, 1, 0.3],
          transition: {
            duration: 0.6,
            repeat: Infinity,
            ease: 'easeInOut'
          }
        }
      };
    }
    // Idle breathing
    return {
      animate: {
        scaleY: [0.2, 0.3, 0.2],
        transition: {
          duration: 2,
          repeat: Infinity,
          ease: 'easeInOut'
        }
      }
    };
  };

  return (
    <div className="flex items-center justify-center h-16 gap-1">
      {[...Array(bars)].map((_, i) => {
        const delay = i * 0.03;
        return (
          <motion.div
            key={i}
            className="w-1 bg-current rounded-full"
            style={{ 
              color: getWaveColor(),
              height: '100%',
              transformOrigin: 'center'
            }}
            initial={{ scaleY: 0.2 }}
            animate={{
              scaleY: isRecording || isSpeaking || isAISpeaking 
                ? [0.3, Math.random() * 0.7 + 0.3, 0.3]
                : [0.2, 0.25, 0.2],
            }}
            transition={{
              duration: isRecording || isSpeaking || isAISpeaking ? 0.5 : 2,
              repeat: Infinity,
              delay: delay,
              ease: 'easeInOut'
            }}
          />
        );
      })}
    </div>
  );
};

export default VoiceWaveform;
