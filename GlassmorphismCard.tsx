'use client';

import { useRef } from 'react';
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';

export default function GlassmorphismCard() {
  const cardRef = useRef<HTMLDivElement>(null);

  // Mouse position tracking with spring physics for smooth movement
  const mouseX = useMotionValue(0);
  const mouseY = useMotionValue(0);

  const rotateX = useSpring(useTransform(mouseY, [-0.5, 0.5], [15, -15]), {
    stiffness: 300,
    damping: 30
  });
  const rotateY = useSpring(useTransform(mouseX, [-0.5, 0.5], [-15, 15]), {
    stiffness: 300,
    damping: 30
  });

  const shineX = useSpring(useTransform(mouseX, [-0.5, 0.5], [0, 100]), {
    stiffness: 150,
    damping: 20
  });
  const shineY = useSpring(useTransform(mouseY, [-0.5, 0.5], [0, 100]), {
    stiffness: 150,
    damping: 20
  });

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!cardRef.current) return;

    const rect = cardRef.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

    // Normalize coordinates to -0.5 to 0.5 range
    mouseX.set((e.clientX - centerX) / rect.width);
    mouseY.set((e.clientY - centerY) / rect.height);
  };

  const handleMouseLeave = () => {
    mouseX.set(0);
    mouseY.set(0);
  };

  return (
    <div className="min-h-screen w-full flex items-center justify-center bg-gradient-to-br from-indigo-950 via-purple-900 to-pink-900 p-8">
      <motion.div
        ref={cardRef}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        style={{
          rotateX,
          rotateY,
          transformStyle: 'preserve-3d',
        }}
        className="relative w-[420px] h-[260px] cursor-pointer"
        whileHover={{ scale: 1.02 }}
        transition={{ type: 'spring', stiffness: 300, damping: 20 }}
      >
        {/* Main Card */}
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-white/20 to-white/5 backdrop-blur-xl border border-white/30 shadow-2xl overflow-hidden">

          {/* Holographic Shine Overlay */}
          <motion.div
            className="absolute inset-0 opacity-0 hover:opacity-100 transition-opacity duration-300"
            style={{
              background: `radial-gradient(circle at ${shineX}% ${shineY}%, rgba(255,255,255,0.4) 0%, transparent 50%)`,
              mixBlendMode: 'overlay',
            }}
          />

          {/* Rainbow Holographic Effect */}
          <motion.div
            className="absolute inset-0"
            style={{
              background: `linear-gradient(135deg,
                transparent 0%,
                rgba(255,100,200,0.3) ${shineX}%,
                rgba(100,200,255,0.3) ${shineY}%,
                transparent 100%)`,
              mixBlendMode: 'color-dodge',
            }}
          />

          {/* Content Container */}
          <div className="relative h-full p-8 flex flex-col justify-between" style={{ transform: 'translateZ(20px)' }}>

            {/* Top Section - Chip & Logo */}
            <div className="flex items-start justify-between">
              {/* EMV Chip */}
              <div className="relative">
                <svg width="50" height="40" viewBox="0 0 50 40" className="drop-shadow-lg">
                  <rect width="50" height="40" rx="4" fill="url(#chipGradient)" />
                  <defs>
                    <linearGradient id="chipGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                      <stop offset="0%" stopColor="#FFD700" />
                      <stop offset="50%" stopColor="#FFA500" />
                      <stop offset="100%" stopColor="#FF8C00" />
                    </linearGradient>
                  </defs>
                  {/* Chip Pattern */}
                  <g opacity="0.4">
                    <line x1="15" y1="0" x2="15" y2="40" stroke="#000" strokeWidth="1" />
                    <line x1="25" y1="0" x2="25" y2="40" stroke="#000" strokeWidth="1" />
                    <line x1="35" y1="0" x2="35" y2="40" stroke="#000" strokeWidth="1" />
                    <line x1="0" y1="15" x2="50" y2="15" stroke="#000" strokeWidth="1" />
                    <line x1="0" y1="25" x2="50" y2="25" stroke="#000" strokeWidth="1" />
                  </g>
                </svg>
              </div>

              {/* Contactless Icon */}
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" className="opacity-70">
                <path d="M12 18C13.657 18 15 16.657 15 15C15 13.343 13.657 12 12 12" stroke="white" strokeWidth="2" strokeLinecap="round"/>
                <path d="M12 22C15.866 22 19 18.866 19 15C19 11.134 15.866 8 12 8" stroke="white" strokeWidth="2" strokeLinecap="round"/>
                <path d="M12 26C17.523 26 22 21.523 22 16C22 10.477 17.523 6 12 6" stroke="white" strokeWidth="2" strokeLinecap="round" opacity="0.5"/>
              </svg>
            </div>

            {/* Middle Section - Card Number */}
            <div className="space-y-6">
              <div className="flex gap-6 text-white font-mono text-xl tracking-[0.3em] drop-shadow-lg">
                <span>4532</span>
                <span>8976</span>
                <span>3421</span>
                <span>7890</span>
              </div>
            </div>

            {/* Bottom Section - Name & Expiry */}
            <div className="flex items-end justify-between">
              <div className="space-y-1">
                <p className="text-white/60 text-xs uppercase tracking-wider font-medium">Card Holder</p>
                <p className="text-white text-lg font-semibold tracking-wide drop-shadow-md">
                  Alex Morgan
                </p>
              </div>

              <div className="space-y-1 text-right">
                <p className="text-white/60 text-xs uppercase tracking-wider font-medium">Expires</p>
                <p className="text-white text-lg font-semibold tracking-wider drop-shadow-md">
                  12/28
                </p>
              </div>
            </div>
          </div>

          {/* Decorative Elements */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-bl from-white/10 to-transparent rounded-full blur-3xl" />
          <div className="absolute bottom-0 left-0 w-48 h-48 bg-gradient-to-tr from-purple-500/10 to-transparent rounded-full blur-2xl" />
        </div>

        {/* Outer Glow */}
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-purple-500/20 to-pink-500/20 blur-xl -z-10" />
      </motion.div>

      {/* Instructions */}
      <div className="absolute bottom-8 text-center">
        <p className="text-white/50 text-sm font-medium">
          Hover over the card to see the magic ✨
        </p>
      </div>
    </div>
  );
}
