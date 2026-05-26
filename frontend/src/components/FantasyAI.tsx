import React from 'react';
import { motion } from 'framer-motion';
import { Trophy, Target, Shield, AlertTriangle, TrendingUp, Star } from 'lucide-react';

const FantasyAI = () => {
  const recommendations = [
    { type: 'Captain', name: 'Rohit Sharma', reason: 'Aggressive start in powerplay, high boundary percentage.', icon: <Star className="text-primary" /> },
    { type: 'Safe Pick', name: 'Jasprit Bumrah', reason: 'Consistently picking wickets at an economy under 6.0.', icon: <Shield className="text-secondary" /> },
    { type: 'Differential', name: 'Tim David', reason: 'Late order finisher, high strike rate against spin.', icon: <AlertTriangle className="text-accent" /> }
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black gradient-text flex items-center gap-2">
          <Trophy size={24} /> FANTASY AI ASSISTANT
        </h2>
        <span className="text-[10px] bg-white/5 border border-white/10 px-2 py-1 rounded font-bold text-slate-500 uppercase tracking-widest">
          AI Analysis • Match 48
