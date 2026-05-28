import React from 'react';
import { motion } from 'framer-motion';
import { Check, Zap, Crown, Rocket, Code, Key, Book } from 'lucide-react';

const DeveloperPortal = () => {
  const plans = [
    { 
      name: 'Free', 
      price: '$0', 
      features: ['Basic Live Scores', 'Standard Latency', '100 API Req/Day', 'Community Support'],
      icon: <Rocket className="text-slate-400" />,
      color: 'border-white/5'
    },
    { 
      name: 'Pro', 
      price: '$49', 
      features: ['Real-time WebSockets', 'XGBoost Win Probabilities', '10k API Req/Day', 'Email Support'],
      icon: <Zap className="text-primary" />,
      color: 'border-primary/30 bg-primary/5'
    },
    { 
      name: 'Enterprise', 
      price: 'Custom', 
      features: ['Full Historical Data', 'Dedicated ML Instances', 'Unlimited Requests', '24/7 Priority Support'],
      icon: <Crown className="text-accent" />,
      color: 'border-accent/30 bg-accent/5'
    }
  ];

  return (
    <div className="space-y-16">
      <div className="text-center space-y-4">
        <h1 className="text-5xl font-black tracking-tight">DEVELOPER ECOSYSTEM</h1>
        <p className="text-slate-400 max-w-2xl mx-auto">
          Build the next generation of sports applications using our high-performance APIs and real-time data streams.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {plans.map((plan, i) => (
          <motion.div 
            key={i}
            whileHover={{ y: -10 }}
            className={`glass-panel p-8 space-y-8 border ${plan.color} relative overflow-hidden`}
          >
            {plan.name === 'Pro' && (
              <div className="absolute top-0 right-0 bg-primary text-white text-[8px] font-black uppercase px-3 py-1 rounded-bl-lg">MOST POPULAR</div>
            )}
            <div className="flex items-center justify-between">
              <div className="p-3 bg-white/5 rounded-2xl">{plan.icon}</div>
              <div className="text-2xl font-black">{plan.price}<span className="text-xs text-slate-500">/mo</span></div>
            </div>
            <div className="space-y-2">
              <h3 className="text-xl font-bold">{plan.name}</h3>
              <p className="text-xs text-slate-500">Professional grade data access.</p>
            </div>
            <ul className="space-y-4">
              {plan.features.map((f, j) => (
                <li key={j} className="flex items-center gap-3 text-xs text-slate-300">
                  <Check size={14} className="text-primary" /> {f}
                </li>
              ))}
            </ul>
            <button className="w-full py-3 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-xs font-black transition-all">
              CHOOSE PLAN
            </button>
          </motion.div>
        ))}
      </div>

      <div className="glass-panel p-10 border-white/5 space-y-8 bg-gradient-to-r from-background to-white/[0.02]">
         <div className="flex items-center gap-4">
            <div className="p-4 bg-primary/20 rounded-2xl">
               <Code className="text-primary" />
            </div>
            <div>
               <h2 className="text-2xl font-black">Public Developer APIs</h2>
               <p className="text-slate-500 text-sm">Integrate CricPulse AI directly into your stack.</p>
            </div>
         </div>
         
         <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-4">
               <div className="flex items-center gap-3 text-xs font-bold text-slate-400 uppercase tracking-widest">
                  <Key size={14} /> Your API Keys
               </div>
               <div className="p-4 bg-black/40 border border-white/10 rounded-xl flex items-center justify-between font-mono text-xs">
                  <span className="text-slate-500">cp_live_••••••••••••••••••••••••</span>
                  <button className="text-primary hover:underline">Reveal</button>
               </div>
            </div>
            <div className="space-y-4">
               <div className="flex items-center gap-3 text-xs font-bold text-slate-400 uppercase tracking-widest">
                  <Book size={14} /> Documentation
               </div>
               <div className="flex gap-4">
                  <button className="flex-1 py-3 bg-white/5 border border-white/10 rounded-xl text-[10px] font-black uppercase tracking-widest">REST API</button>
                  <button className="flex-1 py-3 bg-white/5 border border-white/10 rounded-xl text-[10px] font-black uppercase tracking-widest">WebSockets</button>
               </div>
            </div>
         </div>
      </div>
    </div>
  );
};

export default DeveloperPortal;
