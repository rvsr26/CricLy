import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { setCredentials } from '../store/store';
import api from '../services/api';
import { Zap, Mail, Lock, ArrowRight, UserCheck } from 'lucide-react';
import { motion } from 'framer-motion';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/auth/login', { username, password });
      dispatch(setCredentials(res.data));
      navigate('/scores');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed. Check credentials or seed database.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemoRole = (user: string, pass: string) => {
    setUsername(user);
    setPassword(pass);
  };

  return (
    <div className="min-h-[75vh] flex flex-col items-center justify-center space-y-6">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="glass-panel p-10 w-full max-w-md space-y-8 relative overflow-hidden rounded-3xl"
      >
        <div className="absolute -top-24 -right-24 w-48 h-48 bg-primary/20 rounded-full blur-3xl" />
        
        <div className="text-center space-y-2">
          <div className="inline-flex p-3 bg-primary/20 rounded-2xl mb-2">
            <Zap className="text-primary fill-primary" />
          </div>
          <h2 className="text-3xl font-black">Welcome Back</h2>
          <p className="text-slate-400 text-sm">Access your CricPulse AI dashboard</p>
        </div>

        {error && (
          <div className="p-3 bg-accent/10 border border-accent/20 text-accent text-sm rounded-xl text-center font-medium">
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-6">
          <div className="space-y-2">
            <label className="text-xs font-bold uppercase tracking-widest text-slate-500">Username / Email</label>
            <div className="relative">
              <Mail className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-xl py-3 pl-10 pr-4 outline-none focus:border-primary transition-colors text-sm"
                placeholder="admin / analyst / viewer"
                required
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-bold uppercase tracking-widest text-slate-500">Password</label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-xl py-3 pl-10 pr-4 outline-none focus:border-primary transition-colors text-sm"
                placeholder="••••••••"
                required
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-4 bg-primary hover:bg-primary/90 text-white font-black rounded-xl shadow-lg shadow-primary/20 flex items-center justify-center gap-2 transition-all active:scale-95 disabled:opacity-50"
          >
            {loading ? 'AUTHENTICATING...' : 'SIGN IN'}
            <ArrowRight size={20} />
          </button>
        </form>

        <div className="space-y-3 pt-4 border-t border-white/5">
          <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest text-center flex items-center justify-center gap-1">
            <UserCheck size={12} /> One-Click Role Testing
          </div>
          <div className="grid grid-cols-3 gap-2">
            <button 
              type="button" 
              onClick={() => fillDemoRole('admin', 'admin123')}
              className="px-2 py-1.5 bg-accent/10 border border-accent/20 text-accent rounded-lg text-[10px] font-black uppercase hover:bg-accent/20 transition-all"
            >
              ADMIN
            </button>
            <button 
              type="button" 
              onClick={() => fillDemoRole('analyst', 'analyst123')}
              className="px-2 py-1.5 bg-primary/10 border border-primary/20 text-primary rounded-lg text-[10px] font-black uppercase hover:bg-primary/20 transition-all"
            >
              SCORER
            </button>
            <button 
              type="button" 
              onClick={() => fillDemoRole('viewer', 'fan123')}
              className="px-2 py-1.5 bg-white/5 border border-white/10 text-slate-300 rounded-lg text-[10px] font-black uppercase hover:bg-white/10 transition-all"
            >
              VIEWER
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default Login;
