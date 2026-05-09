import React, { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Maximize2, Minimize2, X } from 'lucide-react';

const FloatingCamera = ({ videoRef, isCameraOn, onClose }) => {
  const [position, setPosition] = useState({ x: window.innerWidth - 220, y: window.innerHeight - 220 });
  const [size, setSize] = useState('medium'); // small, medium, large
  const [isDragging, setIsDragging] = useState(false);
  const dragRef = useRef(null);
  const dragStart = useRef({ x: 0, y: 0 });
  const floatingVideoRef = useRef(null); // Separate ref for floating video element

  // Sync the stream from parent videoRef to our floating video
  useEffect(() => {
    if (isCameraOn && videoRef?.current?.srcObject && floatingVideoRef.current) {
      console.log('[FloatingCamera] Syncing stream to floating video');
      floatingVideoRef.current.srcObject = videoRef.current.srcObject;
      floatingVideoRef.current.play().catch(err => {
        console.error('[FloatingCamera] Error playing video:', err);
      });
    }
  }, [isCameraOn, videoRef]);

  const sizes = {
    small: { width: 120, height: 90 },
    medium: { width: 180, height: 135 },
    large: { width: 280, height: 210 }
  };

  const handleMouseDown = (e) => {
    if (e.target.closest('.control-button')) return;
    setIsDragging(true);
    dragStart.current = {
      x: e.clientX - position.x,
      y: e.clientY - position.y
    };
  };

  const handleMouseMove = (e) => {
    if (!isDragging) return;
    
    const newX = e.clientX - dragStart.current.x;
    const newY = e.clientY - dragStart.current.y;
    
    // Constrain to viewport
    const maxX = window.innerWidth - sizes[size].width - 20;
    const maxY = window.innerHeight - sizes[size].height - 20;
    
    setPosition({
      x: Math.max(20, Math.min(newX, maxX)),
      y: Math.max(20, Math.min(newY, maxY))
    });
  };

  const handleMouseUp = () => {
    if (isDragging) {
      setIsDragging(false);
      snapToCorner();
    }
  };

  const snapToCorner = () => {
    const { x, y } = position;
    const { width, height } = sizes[size];
    const centerX = x + width / 2;
    const centerY = y + height / 2;
    const screenCenterX = window.innerWidth / 2;
    const screenCenterY = window.innerHeight / 2;

    let snapX = x;
    let snapY = y;

    // Snap to corners
    if (centerX < screenCenterX && centerY < screenCenterY) {
      // Top-left
      snapX = 20;
      snapY = 20;
    } else if (centerX >= screenCenterX && centerY < screenCenterY) {
      // Top-right
      snapX = window.innerWidth - width - 20;
      snapY = 20;
    } else if (centerX < screenCenterX && centerY >= screenCenterY) {
      // Bottom-left
      snapX = 20;
      snapY = window.innerHeight - height - 20;
    } else {
      // Bottom-right
      snapX = window.innerWidth - width - 20;
      snapY = window.innerHeight - height - 20;
    }

    setPosition({ x: snapX, y: snapY });
  };

  useEffect(() => {
    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
      return () => {
        window.removeEventListener('mousemove', handleMouseMove);
        window.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging, position]);

  const toggleSize = () => {
    const sizeOrder = ['small', 'medium', 'large'];
    const currentIndex = sizeOrder.indexOf(size);
    const nextSize = sizeOrder[(currentIndex + 1) % sizeOrder.length];
    setSize(nextSize);
  };

  if (!isCameraOn) {
    return null;
  }

  return (
    <motion.div
      ref={dragRef}
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ 
        opacity: 1, 
        scale: 1,
        x: position.x,
        y: position.y
      }}
      transition={{ type: 'spring', stiffness: 300, damping: 30 }}
      style={{
        width: sizes[size].width,
        height: sizes[size].height,
        position: 'fixed',
        zIndex: 9999,
        cursor: isDragging ? 'grabbing' : 'grab'
      }}
      onMouseDown={handleMouseDown}
      className="group"
    >
      <div className="relative w-full h-full rounded-2xl overflow-hidden shadow-2xl border-2 border-primary-500/30 bg-dark-900">
        {/* Video */}
        <video
          ref={floatingVideoRef}
          autoPlay
          playsInline
          muted
          className="w-full h-full object-cover"
          style={{ transform: 'scaleX(-1)', display: 'block' }}
          onLoadedMetadata={(e) => console.log('[FloatingCamera] Video loaded', e.target.readyState)}
          onPlay={() => console.log('[FloatingCamera] Video playing')}
        />
        
        {/* Overlay controls (show on hover) */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-200">
          <div className="absolute bottom-2 left-2 right-2 flex justify-between items-center">
            <button
              onClick={toggleSize}
              className="control-button p-1.5 bg-dark-800/80 hover:bg-dark-700 rounded-lg transition-colors"
              title="Resize camera"
            >
              {size === 'large' ? (
                <Minimize2 className="w-3 h-3 text-white" />
              ) : (
                <Maximize2 className="w-3 h-3 text-white" />
              )}
            </button>
            
            {onClose && (
              <button
                onClick={onClose}
                className="control-button p-1.5 bg-error-600/80 hover:bg-error-500 rounded-lg transition-colors"
                title="Close camera"
              >
                <X className="w-3 h-3 text-white" />
              </button>
            )}
          </div>
        </div>

        {/* Corner indicator */}
        <div className="absolute top-2 right-2 w-2 h-2 bg-accent-500 rounded-full animate-pulse" />
      </div>
    </motion.div>
  );
};

export default FloatingCamera;
