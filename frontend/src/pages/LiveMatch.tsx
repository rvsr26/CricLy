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
               <span className="px-2 py-1 bg-white/5 rounded text-[10px]">CRR {displayState.current_rr}</span>
               <span className="px-2 py-1 bg-white/5 rounded text-[10px]">EXTRAS {displayState.extras}</span>
            </div>
          </div>

          <div className="flex-1 flex flex-col items-center justify-center gap-2">
             <div className="flex items-center gap-12">
               <div className="text-4xl font-black tracking-tighter">MI</div>
               <div className="w-20 h-20 rounded-full bg-white/5 border border-white/10 flex items-center justify-center text-[10px] text-slate-500 italic font-black uppercase tracking-widest">VS</div>
               <div className="text-4xl font-black tracking-tighter">CSK</div>
             </div>
             <div className="mt-4 px-4 py-1.5 bg-primary/10 border border-primary/20 rounded-full text-[10px] text-primary font-black uppercase tracking-[0.2em]">
                {liveState.status} • WANKHEDE STADIUM
             </div>
          </div>

          <div className="flex-1 text-center md:text-right">
             {displayState.target ? (
               <div className="space-y-4">
                 <div className="text-xs text-slate-500 font-black uppercase tracking-widest">Target: {displayState.target}</div>
                 <div className="text-3xl font-black text-accent drop-shadow-[0_0_15px_rgba(244,63,94,0.3)]">
                   NEED {displayState.required_runs} RUNS
                 </div>
                 <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                    Off {((20 - displayState.overs) * 6).toFixed(0)} Balls • REQ RR {displayState.required_rr}
                 </div>
               </div>
             ) : (
               <div className="text-slate-500 font-black uppercase text-sm tracking-widest">Innings 1 in Progress</div>
             )}
          </div>
        </div>
      </div>

      {/* --- Main Content --- */}
      <div className="lg:col-span-8 space-y-8">
        <FantasyAI />

        <div className="flex gap-4 p-1.5 bg-white/5 rounded-2xl border border-white/5">
          {['scorecard', 'commentary', 'visuals'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`flex-1 py-3 rounded-xl text-[10px] font-black uppercase tracking-[0.2em] transition-all ${
                activeTab === tab ? 'bg-primary text-white shadow-xl shadow-primary/30' : 'text-slate-500 hover:text-white'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="glass-panel p-8 min-h-[500px]">
          <AnimatePresence mode="wait">
            {activeTab === 'scorecard' && (
              <motion.div key="sc" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="space-y-12">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div className="space-y-6">
                    <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.2em] flex items-center gap-2">
                      <Users size={16} className="text-primary" /> Batting Performance
                    </h3>
                    <div className="space-y-2">
                       <div className="flex justify-between items-center p-4 bg-primary/10 border border-primary/20 rounded-xl">
                          <div className="font-bold">{displayState.striker_name}*</div>
                          <div className="text-xl font-black text-primary">{displayState.striker_runs} <span className="text-xs font-bold text-slate-500">({displayState.striker_balls})</span></div>
                       </div>
                       <div className="flex justify-between items-center p-4 bg-white/5 border border-white/5 rounded-xl text-slate-400">
                          <div className="font-bold">{displayState.non_striker_name}</div>
                          <div className="text-xl font-black">{displayState.non_striker_runs} <span className="text-xs font-bold">({displayState.non_striker_balls})</span></div>
                       </div>
                    </div>
                  </div>

                  <div className="space-y-6">
                    <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.2em] flex items-center gap-2">
                      <Activity size={16} className="text-secondary" /> Bowling Analysis
                    </h3>
                    <div className="p-4 bg-secondary/10 border border-secondary/20 rounded-xl flex justify-between items-center">
                       <div className="font-bold">{displayState.bowler_name}</div>
                       <div className="text-xl font-black text-secondary">
                          {displayState.bowler_wickets}-{displayState.bowler_runs} <span className="text-xs font-bold text-slate-500">({displayState.bowler_overs})</span>
                       </div>
                    </div>
                  </div>
                </div>

                <div className="space-y-6">
                   <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.2em]">Over Timeline</h3>
                   <div className="flex gap-3 overflow-x-auto pb-4">
                     {displayState.over_summary?.map((ball: any, i: number) => (
                       <div key={i} className={`w-12 h-12 shrink-0 rounded-2xl flex items-center justify-center font-black text-sm border-2 ${
                         ball === 'W' ? 'bg-accent/20 border-accent text-accent' : 
                         ball === '4' || ball === '6' ? 'bg-primary/20 border-primary text-primary' :
                         'bg-white/5 border-white/10 text-white'
                       }`}>
                         {ball}
                       </div>
                     ))}
                   </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'commentary' && (
              <motion.div key="comm" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="space-y-6">
                <div className="flex items-start gap-6 p-6 rounded-2xl bg-primary/5 border border-primary/20 relative overflow-hidden">
                  <div className="absolute top-0 right-0 p-2 bg-primary/20 text-primary text-[8px] font-black uppercase tracking-widest rounded-bl-xl">GPT-4 ENGINE</div>
                  <div className="p-4 bg-primary rounded-2xl shadow-lg shadow-primary/20">
                    <MessageSquare size={24} className="text-white" />
                  </div>
                  <div className="space-y-2">
                    <div className="text-[10px] font-black text-primary uppercase tracking-[0.3em]">AI Pulse Insights</div>
                    <p className="text-lg font-medium italic leading-relaxed text-slate-200">{displayState.last_commentary || "Awaiting the next delivery for AI synthesis..."}</p>
