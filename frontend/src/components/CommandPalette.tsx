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

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-[15vh] px-4">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setIsOpen(false)}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm"
          />
          
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: -20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: -20 }}
            className="relative w-full max-w-2xl overflow-hidden bg-[#1a1c2c]/90 border border-white/10 rounded-2xl shadow-2xl backdrop-blur-xl"
          >
            <div className="flex items-center p-4 border-b border-white/10">
              <Search className="text-gray-400 mr-3" size={20} />
              <input
                autoFocus
                placeholder="Type a command or search..."
                className="flex-1 bg-transparent border-none outline-none text-white placeholder-gray-500 text-lg"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <div className="flex items-center gap-1">
                <kbd className="px-2 py-1 text-xs font-semibold text-gray-400 bg-white/5 border border-white/10 rounded">ESC</kbd>
              </div>
            </div>

            <div className="max-h-[60vh] overflow-y-auto p-2">
              {filteredCommands.length > 0 ? (
                filteredCommands.map((cmd) => (
                  <button
                    key={cmd.id}
                    onClick={() => {
