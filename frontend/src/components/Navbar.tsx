import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { RootState, logout } from '../store/store';
import { LayoutDashboard, LogOut, PlayCircle, Trophy, User, Zap, Activity, BarChart3, Brain } from 'lucide-react';

const Navbar = () => {
  const { isAuthenticated, user } = useSelector((state: RootState) => state.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogout = () => {
    dispatch(logout());
    navigate('/login');
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 px-6 py-4">
      <div className="max-w-7xl mx-auto glass-panel px-6 py-3 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 group">
          <div className="p-2 bg-primary/20 rounded-lg group-hover:bg-primary/30 transition-colors">
            <Zap className="text-primary fill-primary" size={20} />
          </div>
          <span className="text-2xl font-black tracking-tighter gradient-text">CRICPULSE AI</span>
        </Link>

        <div className="hidden md:flex items-center gap-8 text-[11px] font-bold uppercase tracking-widest text-slate-400">
          <Link to="/scores" className="hover:text-primary transition-colors flex items-center gap-2">
            <Activity size={14} /> Live Hub
          </Link>
          <Link to="/analytics" className="hover:text-primary transition-colors flex items-center gap-2">
            <BarChart3 size={14} /> Analytics
          </Link>
          <Link to="/ai-insights" className="hover:text-primary transition-colors flex items-center gap-2">
            <Brain size={14} /> AI Insights
          </Link>
          {user?.role === 'admin' && (
            <Link to="/admin" className="text-accent hover:opacity-80 transition-opacity flex items-center gap-2">
              <LayoutDashboard size={14} /> Scoring
            </Link>
          )}
        </div>

        <div className="flex items-center gap-4">
          {isAuthenticated ? (
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2 px-3 py-1.5 bg-white/5 rounded-full border border-white/10">
