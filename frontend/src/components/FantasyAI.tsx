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
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {recommendations.map((rec, i) => (
          <motion.div 
            key={i}
            whileHover={{ y: -5 }}
            className="glass-panel p-6 border-white/5 space-y-4 bg-gradient-to-br from-white/[0.02] to-transparent"
          >
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-black uppercase tracking-widest text-slate-500">{rec.type}</span>
              {rec.icon}
            </div>
            <div className="text-lg font-black">{rec.name}</div>
            <p className="text-xs text-slate-400 leading-relaxed">{rec.reason}</p>
          </motion.div>
        ))}
      </div>
