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
