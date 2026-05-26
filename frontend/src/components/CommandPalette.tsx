import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, Trophy, Settings, Layout, Zap, History } from 'lucide-react';

const CommandPalette: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        setIsOpen((prev) => !prev);
      }
      if (e.key === 'Escape') {
        setIsOpen(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const commands = [
    { id: 'home', title: 'Go to Home', icon: <Layout size={18} />, action: () => navigate('/') },
    { id: 'matches', title: 'View Live Matches', icon: <Zap size={18} />, action: () => navigate('/scores') },
    { id: 'scoring', title: 'Open Scoring Panel', icon: <Trophy size={18} />, action: () => navigate('/admin') },
    { id: 'dev', title: 'Developer Portal', icon: <Settings size={18} />, action: () => navigate('/analytics') },
    { id: 'insights', title: 'AI Insights', icon: <History size={18} />, action: () => navigate('/ai-insights') },
  ];

  const filteredCommands = commands.filter((cmd) =>
    cmd.title.toLowerCase().includes(query.toLowerCase())
  );

