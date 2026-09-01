/* eslint-disable */
﻿import React, { useState, useEffect, useRef } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../services/api";
import { Save, Undo, ArrowLeftRight, Edit3, Circle, AlertCircle, X, RefreshCw, ChevronDown } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const WICKET_TYPES = [
  { value: "bowled", label: "Bowled" },
  { value: "caught", label: "Caught" },
  { value: "lbw", label: "LBW" },
  { value: "run_out", label: "Run Out" },
  { value: "stumped", label: "Stumped" },
  { value: "hit_wicket", label: "Hit Wicket" },
  { value: "retired_hurt", label: "Retired Hurt" },
];

const ScoringPanel: React.FC = () => {
  const { id } = useParams();
  const [match, setMatch] = useState<any>(null);
  const [players, setPlayers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [isWicket, setIsWicket] = useState(false);
  const [eventType, setEventType] = useState("normal");
  const [showWicketModal, setShowWicketModal] = useState(false);
  const [showBowlerModal, setShowBowlerModal] = useState(false);
  const [pendingRuns, setPendingRuns] = useState<number | null>(null);
  const [wicketType, setWicketType] = useState("bowled");
  const [dismissedPlayerId, setDismissedPlayerId] = useState("");
  const [fielderPlayerId, setFielderPlayerId] = useState("");
  const [newBowlerId, setNewBowlerId] = useState("");
  const [newStrikerId, setNewStrikerId] = useState("");
  const [liveState, setLiveState] = useState<any>(null);
  const [overHistory, setOverHistory] = useState<string[]>([]);
  const [overComplete, setOverComplete] = useState(false);
  const lastBallCount = useRef(0);

  const fetchMatch = async () => {
    try {
      const [matchRes, liveRes] = await Promise.all([
        api.get(`/matches/${id}`),
        api.get(`/matches/${id}/live`).catch(() => ({ data: null })),
      ]);
      setMatch(matchRes.data);
      if (liveRes.data) setLiveState(liveRes.data);

      // Load players for bowler/batsman picker
      if (matchRes.data.team1_id && matchRes.data.team2_id) {
        const [t1Res, t2Res] = await Promise.all([
          api.get("/players", { params: { team_id: matchRes.data.team1_id, size: 50 } }),
          api.get("/players", { params: { team_id: matchRes.data.team2_id, size: 50 } }),
        ]);
        setPlayers([...(t1Res.data.items || []), ...(t2Res.data.items || [])]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchMatch(); }, [id]);

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement || e.target instanceof HTMLSelectElement) return;
      const key = e.key.toLowerCase();
      if (["0","1","2","3","4","5","6"].includes(key)) handleScore(parseInt(key));
      else if (key === "w") { setPendingRuns(0); setShowWicketModal(true); }
      else if (key === "u") handleUndo();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [id, match, eventType]);

  const handleScore = async (runsValue: number) => {
    if (isWicket || pendingRuns === runsValue && showWicketModal) {
      setPendingRuns(runsValue);
      setShowWicketModal(true);
      return;
    }

    try {
      let extras = 0;
      let runsOffBat = runsValue;
      if (eventType === "wide" || eventType === "no_ball") {
        extras = 1;
      } else if (eventType === "leg_bye" || eventType === "bye") {
        extras = runsValue;
        runsOffBat = 0;
      }

      const payload: any = {
        match_id: id,
        innings: match?.current_innings || 1,
        runs_off_bat: runsOffBat,
        extras,
        event_type: eventType,
        is_wicket: false,
      };

      const res = await api.post(`/matches/${id}/ball`, payload);
      const newHistory = [...overHistory, runsOffBat.toString()];

      // Check if over complete (6 legal balls)
      const legalBalls = newHistory.filter((b) => !["Wd", "Nb"].includes(b)).length;
      if (eventType !== "wide" && eventType !== "no_ball" && legalBalls % 6 === 0 && legalBalls > 0) {
        setOverComplete(true);
        setShowBowlerModal(true);
        setOverHistory([]);
      } else {
        setOverHistory(newHistory);
      }

      setEventType("normal");
      await fetchMatch();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error submitting score");
    }
  };

  const handleWicketSubmit = async () => {
    try {
      let extras = 0;
      let runsOffBat = pendingRuns || 0;
      if (eventType === "leg_bye" || eventType === "bye") {
        extras = runsOffBat;
        runsOffBat = 0;
      }
      const payload: any = {
        match_id: id,
        innings: match?.current_innings || 1,
        runs_off_bat: runsOffBat,
        extras,
        event_type: eventType,
        is_wicket: true,
        wicket_type: wicketType,
        dismissed_player_id: dismissedPlayerId || undefined,
        fielder_id: fielderPlayerId || undefined,
      };
      await api.post(`/matches/${id}/ball`, payload);
      setShowWicketModal(false);
      setIsWicket(false);
      setPendingRuns(null);
      setEventType("normal");
      setOverHistory([...overHistory, "W"]);
      await fetchMatch();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error submitting wicket");
    }
  };

  const handleBowlerChange = async () => {
    if (!newBowlerId) { setShowBowlerModal(false); return; }
    try {
      await api.put(`/matches/${id}`, { current_bowler_id: newBowlerId });
    } catch (err) { console.error(err); }
    setShowBowlerModal(false);
    setOverComplete(false);
    await fetchMatch();
  };

  const handleUndo = async () => {
    try {
      await api.post(`/matches/${id}/undo`);
      setOverHistory(overHistory.slice(0, -1));
      await fetchMatch();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Undo failed");
    }
  };

  if (loading) return <div className="h-screen flex items-center justify-center text-primary font-black text-xl animate-pulse">LOADING PANEL...</div>;

  const isInn1 = match?.current_innings === 1;
  const currentScore = isInn1 ? match?.inn1_score : match?.inn2_score;
  const currentWickets = isInn1 ? match?.inn1_wickets : match?.inn2_wickets;
  const currentOvers = isInn1 ? match?.inn1_overs : match?.inn2_overs;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Header */}
      <div className="lg:col-span-12 glass-panel p-6 flex justify-between items-center border-accent/20">
        <div>
          <h1 className="text-xl font-bold">Scoring Panel: <span className="gradient-text">{match?.title}</span></h1>
          <p className="text-xs text-slate-400 font-bold uppercase tracking-widest mt-1">
            Innings {match?.current_innings} • {isInn1 ? "Batting 1st" : `Chasing Target ${match?.target}`}
          </p>
        </div>
        <div className="flex gap-3">
          <button onClick={fetchMatch} className="p-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors">
            <RefreshCw size={16} />
          </button>
          <button onClick={handleUndo} className="glass-button flex items-center gap-2 text-accent">
            <Undo size={16} /> UNDO LAST
          </button>
        </div>
      </div>

      {/* Scoring Area */}
      <div className="lg:col-span-8 space-y-6">
        <div className="glass-panel p-8">
          {/* Current Status */}
          <div className="flex items-center justify-between mb-6 pb-4 border-b border-white/5">
            <div className="text-4xl font-black">{currentScore}/{currentWickets}</div>
            <div className="text-center">
              <div className="text-slate-500 text-xs font-black uppercase">Overs</div>
              <div className="text-2xl font-bold">{currentOvers}</div>
            </div>
            {!isInn1 && (
              <div className="text-right">
                <div className="text-slate-500 text-xs font-black uppercase">Target</div>
                <div className="text-2xl font-black text-accent">{match?.target}</div>
                <div className="text-xs text-slate-500">Need {match?.target - currentScore} more</div>
              </div>
            )}
          </div>

          {/* Current Over History */}
          <div className="mb-6">
            <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3">This Over</div>
            <div className="flex gap-2 min-h-10">
              {overHistory.map((ball, i) => (
                <div key={i} className={`w-10 h-10 rounded-xl flex items-center justify-center font-black text-sm border-2 ${
                  ball === "W" ? "bg-accent/20 border-accent text-accent" :
                  ball === "4" || ball === "6" ? "bg-primary/20 border-primary text-primary" :
                  "bg-white/5 border-white/10 text-white"
                }`}>{ball}</div>
              ))}
            </div>
          </div>

          {/* Extras Type */}
          <div className="mb-6">
            <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3">Delivery Type</div>
            <div className="flex gap-2 flex-wrap">
              {["normal", "wide", "no_ball", "leg_bye", "bye"].map((type) => (
                <button
                  key={type}
                  onClick={() => setEventType(type)}
                  className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest border transition-all ${
                    eventType === type
                      ? "bg-primary text-white border-primary"
                      : "bg-white/5 text-slate-400 border-white/10 hover:border-white/20"
                  }`}
                >
                  {type.replace("_", " ")}
                </button>
              ))}
            </div>
          </div>

          {/* Score Buttons */}
          <div className="grid grid-cols-4 gap-4">
            {[0, 1, 2, 3, 4, 5, 6].map((r) => (
              <motion.button
                key={r}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => handleScore(r)}
                className={`h-24 rounded-2xl border-2 flex flex-col items-center justify-center transition-all ${
                  r === 4 || r === 6
                    ? "border-primary/50 bg-primary/10 text-primary hover:bg-primary/20"
                    : "border-white/10 bg-white/5 hover:bg-white/10 hover:border-white/20"
                }`}
              >
                <span className="text-3xl font-black">{r}</span>
                <span className="text-[10px] font-bold uppercase opacity-60">Runs</span>
              </motion.button>
            ))}

            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="h-24 rounded-2xl border-2 border-accent/50 bg-accent/10 text-accent flex flex-col items-center justify-center hover:bg-accent/20"
              onClick={() => { setPendingRuns(0); setShowWicketModal(true); }}
            >
              <span className="text-3xl font-black">W</span>
              <span className="text-[10px] font-bold uppercase opacity-60">Wicket</span>
            </motion.button>
          </div>
        </div>
      </div>

      {/* Sidebar Info */}
      <div className="lg:col-span-4 space-y-6">
        <div className="glass-panel p-6">
          <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Batsmen</h3>
          <div className="space-y-3">
            {liveState?.striker_name && (
              <div className="flex justify-between items-center p-3 bg-primary/10 border border-primary/20 rounded-xl">
                <div>
                  <div className="font-bold text-sm">{liveState.striker_name}*</div>
                  <div className="text-[9px] text-primary uppercase font-black">Striker</div>
                </div>
                <div className="text-lg font-black text-primary">{liveState.striker_runs} ({liveState.striker_balls})</div>
              </div>
            )}
            {liveState?.non_striker_name && (
              <div className="flex justify-between items-center p-3 bg-white/5 border border-white/5 rounded-xl text-slate-400">
                <div>
                  <div className="font-bold text-sm">{liveState.non_striker_name}</div>
                  <div className="text-[9px] text-slate-600 uppercase font-black">Non-Striker</div>
                </div>
                <div className="text-lg font-black">{liveState.non_striker_runs} ({liveState.non_striker_balls})</div>
              </div>
            )}
          </div>
        </div>

        <div className="glass-panel p-6">
          <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Current Bowler</h3>
          {liveState?.bowler_name && (
            <div className="p-3 bg-secondary/10 border border-secondary/20 rounded-xl flex justify-between items-center">
              <div>
                <div className="font-bold text-sm">{liveState.bowler_name}</div>
                <div className="text-[9px] text-secondary uppercase font-black">Bowler</div>
              </div>
              <div className="text-lg font-black text-secondary">{liveState.bowler_wickets}-{liveState.bowler_runs} ({liveState.bowler_overs})</div>
            </div>
          )}
          <button
            onClick={() => setShowBowlerModal(true)}
            className="mt-3 w-full px-3 py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-[10px] font-black uppercase transition-all"
          >
            Change Bowler
          </button>
        </div>

        <div className="glass-panel p-6">
          <h3 className="text-xs font-bold text-slate-500 uppercase mb-4">Keyboard Shortcuts</h3>
          <div className="grid grid-cols-2 gap-2">
            {[
              { key: "0-6", label: "Score Runs" },
              { key: "W", label: "Wicket" },
              { key: "U", label: "Undo Last" },
            ].map((item) => (
              <div key={item.key} className="flex items-center justify-between p-2 bg-white/5 rounded border border-white/5">
                <kbd className="px-2 py-0.5 bg-white/10 rounded text-xs font-black text-primary">{item.key}</kbd>
                <span className="text-[10px] text-slate-500 font-bold uppercase">{item.label}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Wicket Modal */}
      <AnimatePresence>
        {showWicketModal && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <motion.div initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.9, opacity: 0 }}
              className="glass-panel p-8 max-w-md w-full space-y-6 border-accent/30">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-black flex items-center gap-2">
                  <AlertCircle size={20} className="text-accent" /> Wicket Details
                </h3>
                <button onClick={() => setShowWicketModal(false)} className="p-1 hover:bg-white/10 rounded-lg transition-colors">
                  <X size={18} />
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="text-[10px] font-black text-slate-500 uppercase tracking-widest block mb-2">Wicket Type</label>
                  <div className="grid grid-cols-2 gap-2">
                    {WICKET_TYPES.map((wt) => (
                      <button key={wt.value} onClick={() => setWicketType(wt.value)}
                        className={`py-2 px-3 rounded-xl text-[10px] font-black uppercase border transition-all ${
                          wicketType === wt.value ? "bg-accent/20 border-accent text-accent" : "bg-white/5 border-white/10 text-slate-400 hover:border-white/20"
                        }`}>
                        {wt.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="text-[10px] font-black text-slate-500 uppercase tracking-widest block mb-2">Dismissed Player</label>
                  <select value={dismissedPlayerId} onChange={(e) => setDismissedPlayerId(e.target.value)}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-3 py-2 text-sm font-medium focus:border-primary outline-none">
                    <option value="">— Select Player —</option>
                    {players.map((p) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>

                {(wicketType === "caught" || wicketType === "stumped" || wicketType === "run_out") && (
                  <div>
                    <label className="text-[10px] font-black text-slate-500 uppercase tracking-widest block mb-2">Fielder</label>
                    <select value={fielderPlayerId} onChange={(e) => setFielderPlayerId(e.target.value)}
                      className="w-full bg-white/5 border border-white/10 rounded-xl px-3 py-2 text-sm font-medium focus:border-primary outline-none">
                      <option value="">— Select Fielder —</option>
                      {players.map((p) => (
                        <option key={p.id} value={p.id}>{p.name}</option>
                      ))}
                    </select>
                  </div>
                )}

                <div>
                  <label className="text-[10px] font-black text-slate-500 uppercase tracking-widest block mb-2">Runs off bat</label>
                  <div className="flex gap-2">
                    {[0, 1, 2, 3, 4, 5, 6].map((r) => (
                      <button key={r} onClick={() => setPendingRuns(r)}
                        className={`flex-1 py-2 rounded-xl text-sm font-black border transition-all ${
                          pendingRuns === r ? "bg-primary/20 border-primary text-primary" : "bg-white/5 border-white/10 hover:border-white/20"
                        }`}>
                        {r}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="flex gap-3">
                <button onClick={() => setShowWicketModal(false)}
                  className="flex-1 py-3 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl font-black text-xs uppercase transition-all">
                  Cancel
                </button>
                <button onClick={handleWicketSubmit}
                  className="flex-1 py-3 bg-accent hover:bg-accent/90 text-white rounded-xl font-black text-xs uppercase transition-all">
                  Record Wicket
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Bowler Change Modal */}
      <AnimatePresence>
        {showBowlerModal && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <motion.div initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.9, opacity: 0 }}
              className="glass-panel p-8 max-w-md w-full space-y-6 border-secondary/30">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-black flex items-center gap-2">
                  <ArrowLeftRight size={18} className="text-secondary" />
                  {overComplete ? "Over Complete — Change Bowler" : "Change Bowler"}
                </h3>
                <button onClick={() => setShowBowlerModal(false)} className="p-1 hover:bg-white/10 rounded-lg transition-colors">
                  <X size={18} />
                </button>
              </div>

              <div>
                <label className="text-[10px] font-black text-slate-500 uppercase tracking-widest block mb-2">Select New Bowler</label>
                <select value={newBowlerId} onChange={(e) => setNewBowlerId(e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-xl px-3 py-2 text-sm font-medium focus:border-secondary outline-none">
                  <option value="">— Select Bowler —</option>
                  {players.map((p) => (
                    <option key={p.id} value={p.id}>{p.name} ({p.role})</option>
                  ))}
                </select>
              </div>

              <div className="flex gap-3">
                <button onClick={() => { setShowBowlerModal(false); setOverComplete(false); }}
                  className="flex-1 py-3 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl font-black text-xs uppercase transition-all">
                  Skip
                </button>
                <button onClick={handleBowlerChange}
                  className="flex-1 py-3 bg-secondary hover:bg-secondary/90 text-white rounded-xl font-black text-xs uppercase transition-all">
                  Confirm
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default ScoringPanel;