import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import api from '../services/api';
import { Save, Undo, ArrowLeftRight, Edit3, Circle, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';

const ScoringPanel = () => {
  const { id } = useParams();
  const [match, setMatch] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [isWicket, setIsWicket] = useState(false);
  const [eventType, setEventType] = useState('normal');
  const [runs, setRuns] = useState(0);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't trigger if typing in an input
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;

      const key = e.key.toLowerCase();
      if (['0', '1', '2', '3', '4', '6'].includes(key)) {
        handleScore(parseInt(key));
      } else if (key === 'w') {
        setIsWicket(true);
        handleScore(0);
      } else if (key === 'u') {
        handleUndo();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [id, match, eventType, isWicket]);

  useEffect(() => {
    const fetchMatch = async () => {
      try {
        const res = await api.get(`/matches/${id}`);
        setMatch(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMatch();
  }, [id]);

  const handleScore = async (runsValue: number) => {
    try {
      await api.post(`/matches/${id}/ball`, {
        match_id: id,
        innings: match.current_innings,
        runs_off_bat: runsValue,
        extras: eventType === 'wide' || eventType === 'no_ball' ? 1 : 0,
        event_type: eventType,
        is_wicket: isWicket,
        wicket_type: isWicket ? 'bowled' : null, // Simplification
      });
      // Reset local states
      setIsWicket(false);
      setEventType('normal');
      // Refresh match state (or use WS update)
    } catch (err) {
      alert("Error submitting score");
    }
  };

  const handleUndo = async () => {
    try {
      await api.post(`/matches/${id}/undo`);
    } catch (err) {
      alert("Undo failed");
    }
  };

  if (loading) return <div>Loading Panel...</div>;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <div className="lg:col-span-12 glass-panel p-6 flex justify-between items-center border-accent/20">
        <h1 className="text-xl font-bold">Admin Scoring Panel: <span className="gradient-text">{match?.title}</span></h1>
        <div className="flex gap-4">
          <button onClick={handleUndo} className="glass-button flex items-center gap-2 text-accent">
            <Undo size={16} /> UNDO LAST
          </button>
          <button className="glass-button flex items-center gap-2 text-primary">
            <ArrowLeftRight size={16} /> CHANGE STRIKE
          </button>
        </div>
      </div>

      <div className="lg:col-span-8 space-y-6">
        <div className="glass-panel p-8">
          <div className="flex justify-between items-center mb-8">
            <div className="space-y-1">
              <div className="text-xs text-slate-500 uppercase font-black tracking-widest">Select Outcome</div>
              <div className="flex gap-4">
                <label className="flex items-center gap-2 cursor-pointer group">
                  <input 
                    type="checkbox" 
                    checked={isWicket} 
                    onChange={e => setIsWicket(e.target.checked)} 
                    className="hidden"
                  />
                  <div className={`w-5 h-5 rounded border ${isWicket ? 'bg-accent border-accent' : 'border-white/20'} group-hover:border-accent transition-colors`} />
                  <span className={isWicket ? 'text-accent font-bold' : 'text-slate-400'}>WICKET</span>
                </label>
                
                <select 
                  value={eventType} 
                  onChange={e => setEventType(e.target.value)}
                  className="bg-white/5 border border-white/10 rounded px-2 py-1 text-xs focus:border-primary outline-none"
                >
                  <option value="normal">NORMAL</option>
                  <option value="wide">WIDE</option>
                  <option value="no_ball">NO BALL</option>
                  <option value="leg_bye">LEG BYE</option>
                </select>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-4 gap-4">
            {[0, 1, 2, 3, 4, 6].map((r) => (
              <motion.button
                key={r}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => handleScore(r)}
                className={`h-24 rounded-2xl border-2 flex flex-col items-center justify-center transition-all ${
                  r === 4 || r === 6 ? 'border-primary/50 bg-primary/10 text-primary' : 'border-white/10 bg-white/5 hover:bg-white/10'
                }`}
              >
                <span className="text-3xl font-black">{r}</span>
                <span className="text-[10px] font-bold uppercase opacity-60">Runs</span>
              </motion.button>
            ))}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="h-24 rounded-2xl border-2 border-accent/50 bg-accent/10 text-accent flex flex-col items-center justify-center"
              onClick={() => { setIsWicket(true); handleScore(0); }}
            >
              <span className="text-3xl font-black">W</span>
              <span className="text-[10px] font-bold uppercase opacity-60">Wicket</span>
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="h-24 rounded-2xl border-2 border-slate-500/50 bg-white/5 flex flex-col items-center justify-center"
            >
              <Edit3 size={24} />
              <span className="text-[10px] font-bold uppercase opacity-60 mt-1">Note</span>
            </motion.button>
          </div>
        </div>

        <div className="glass-panel p-6">
           <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Ball Context (Optional)</h3>
           <div className="grid grid-cols-2 gap-4">
             <div className="space-y-2">
               <label className="text-[10px] text-slate-500 uppercase font-black">Shot Type</label>
               <input className="w-full bg-white/5 border border-white/10 rounded p-2 text-sm" placeholder="e.g. Cover Drive" />
             </div>
             <div className="space-y-2">
               <label className="text-[10px] text-slate-500 uppercase font-black">Delivery</label>
               <input className="w-full bg-white/5 border border-white/10 rounded p-2 text-sm" placeholder="e.g. Yorker" />
             </div>
           </div>
        </div>
      </div>

      <div className="lg:col-span-4 space-y-6">
         <div className="glass-panel p-6">
           <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Current Match State</h3>
           <div className="space-y-4">
              <div className="flex justify-between">
                 <span className="text-slate-400">Score:</span>
                 <span className="font-bold">{match?.inn1_score}/{match?.inn1_wickets}</span>
              </div>
              <div className="flex justify-between">
                 <span className="text-slate-400">Overs:</span>
                 <span className="font-bold">{match?.inn1_overs}</span>
              </div>
           </div>
         </div>

         <div className="glass-panel p-6">
            <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Keyboard Shortcuts</h3>
            <div className="grid grid-cols-2 gap-2">
               {[
                 { key: '0-6', label: 'Runs' },
                 { key: 'W', label: 'Wicket' },
                 { key: 'U', label: 'Undo' },
                 { key: 'S', label: 'Strike' },
               ].map(item => (
                 <div key={item.key} className="flex items-center justify-between p-2 bg-white/5 rounded border border-white/5">
                   <kbd className="px-2 py-0.5 bg-white/10 rounded text-xs font-black text-primary">{item.key}</kbd>
                   <span className="text-[10px] text-slate-500 font-bold uppercase">{item.label}</span>
                 </div>
               ))}
            </div>
         </div>

         <div className="p-4 rounded-xl bg-accent/10 border border-accent/20 flex gap-3">
            <AlertCircle className="text-accent shrink-0" size={18} />
            <p className="text-[11px] text-accent/80 font-medium">
               Scoring is final once submitted to the stream. Use UNDO for mistakes.
            </p>
         </div>
      </div>
    </div>
  );
};

export default ScoringPanel;
