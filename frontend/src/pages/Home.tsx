import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { Trophy, Calendar, Users, Activity } from 'lucide-react';
import { motion } from 'framer-motion';

const Home = () => {
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMatches = async () => {
      try {
        const res = await api.get('/matches');
        setMatches(res.data.items);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMatches();
  }, []);

  return (
    <div className="space-y-12">
      <header className="space-y-2">
        <h1 className="text-5xl font-black tracking-tight">Match Center</h1>
        <p className="text-slate-400 text-lg">Real-time coverage of world-class cricket powered by AI.</p>
      </header>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map(i => (
            <div key={i} className="glass-panel h-64 animate-pulse bg-white/5" />
          ))}
