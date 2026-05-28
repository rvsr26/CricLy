import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { RootState, setLiveState } from '../store/store';
import api from '../services/api';
import { useWebSocket } from '../hooks/useWebSocket';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Activity, MessageSquare, TrendingUp, Info, Users, Zap, Trophy, BarChart3 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import WagonWheel from '../components/WagonWheel';
import FantasyAI from '../components/FantasyAI';

const LiveMatch = () => {
  const { id } = useParams();
  const dispatch = useDispatch();
  const liveState = useSelector((state: RootState) => state.match.liveState);
  const [allEvents, setAllEvents] = useState<any[]>([]);
  const [replayIndex, setReplayIndex] = useState(-1);
  const [isReplaying, setIsReplaying] = useState(false);

  useWebSocket(id);

  useEffect(() => {
    const fetchInitialData = async () => {
      try {
        const [liveRes, eventsRes] = await Promise.all([
          api.get(`/matches/${id}/live`),
          api.get(`/matches/${id}/events`)
        ]);
        
        dispatch(setLiveState(liveRes.data));
        setAllEvents(eventsRes.data);
        
        // Mock wagon wheel data for demo
        setWagonData([
          { wagon_x: 20, wagon_y: 10, runs: 4 },
          { wagon_x: 80, wagon_y: 30, runs: 6 },
          { wagon_x: 45, wagon_y: 85, runs: 1 },
          { wagon_x: 10, wagon_y: 60, runs: 4 },
          { wagon_x: 90, wagon_y: 70, runs: 0 },
          { wagon_x: 50, wagon_y: 20, runs: 2 }
        ]);
      } catch (err) {
        console.error(err);
      }
    };
    fetchInitialData();
  }, [id, dispatch]);

  const displayState = isReplaying && replayIndex !== -1 && allEvents[replayIndex] 
    ? {
        ...liveState,
        score: allEvents[replayIndex].score_at_ball,
        wickets: allEvents[replayIndex].wickets_at_ball,
        overs: allEvents[replayIndex].over_ball,
        last_commentary: allEvents[replayIndex].commentary || liveState.last_commentary
      }
    : liveState;

  const [activeTab, setActiveTab] = useState('scorecard');
  const [wagonData, setWagonData] = useState<any[]>([]);

  if (!liveState) return <div className="h-screen flex items-center justify-center text-primary animate-pulse font-black text-2xl tracking-tighter">PULSE INITIALIZING...</div>;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
      {/* --- Time Travel Controls --- */}
      <div className="lg:col-span-12 flex items-center gap-6 p-4 bg-white/5 border border-white/10 rounded-2xl">
         <button 
           onClick={() => setIsReplaying(!isReplaying)}
           className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${isReplaying ? 'bg-accent text-white' : 'bg-white/10 text-slate-400'}`}
         >
           {isReplaying ? 'Exit Replay' : 'Time-Travel Mode'}
         </button>
         
         <div className="flex-1 flex items-center gap-4">
           <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Match Timeline</span>
           <input 
             type="range" 
             min="0" 
             max={allEvents.length - 1} 
             value={replayIndex === -1 ? allEvents.length - 1 : replayIndex}
             disabled={!isReplaying}
             onChange={(e) => {
               setReplayIndex(parseInt(e.target.value));
               if (!isReplaying) setIsReplaying(true);
             }}
             className="flex-1 accent-primary h-1 bg-white/10 rounded-lg appearance-none cursor-pointer disabled:opacity-30 disabled:cursor-not-allowed"
           />
           <span className="text-[10px] font-black text-primary uppercase">
             {isReplaying && replayIndex !== -1 ? `Ball ${replayIndex + 1}` : 'Live'}
           </span>
         </div>
      </div>

      {/* --- Top Scoreboard --- */}
      <div className="lg:col-span-12 glass-panel p-8 bg-gradient-to-br from-surface to-background border-primary/20 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl -mr-32 -mt-32" />
        
        <div className="flex flex-col md:flex-row items-center justify-between gap-12 relative z-10">
          <div className="flex-1 text-center md:text-left space-y-2">
            <h2 className="text-xs font-black text-primary uppercase tracking-[0.4em] mb-4 flex items-center gap-2 justify-center md:justify-start">
              <span className="relative flex h-2 w-2">
                <span className={`${!isReplaying ? 'animate-ping' : ''} absolute inline-flex h-full w-full rounded-full bg-primary opacity-75`}></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-primary"></span>
              </span>
              {isReplaying ? 'Replaying Historical Data' : 'Live Delivery Update'}
            </h2>
            <div className="flex items-baseline gap-2 justify-center md:justify-start">
               <div className="text-6xl font-black">{displayState.score}/{displayState.wickets}</div>
               <div className="text-xl font-bold text-slate-500 uppercase tracking-widest">({displayState.overs})</div>
            </div>
            <div className="text-slate-400 font-bold flex items-center gap-4 justify-center md:justify-start">
