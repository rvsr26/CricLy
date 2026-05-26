import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Zap } from 'lucide-react';

const LoadingScreen = () => {
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setProgress(p => (p < 100 ? p + 2 : 100));
    }, 30);
    return () => clearInterval(timer);
  }, []);

  return (
    <motion.div 
      initial={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-[100] bg-background flex flex-col items-center justify-center"
    >
      <div className="relative mb-8">
        <motion.div
          animate={{ scale: [1, 1.2, 1], opacity: [0.5, 1, 0.5] }}
          transition={{ repeat: Infinity, duration: 2 }}
          className="p-6 bg-primary/20 rounded-full blur-2xl absolute inset-0"
        />
        <Zap className="text-primary fill-primary relative z-10" size={64} />
      </div>

      <div className="text-center space-y-4">
        <h2 className="text-2xl font-black tracking-tighter gradient-text">PULSE CORE INITIALIZING</h2>
        <div className="w-64 h-1 bg-white/5 rounded-full overflow-hidden border border-white/5">
