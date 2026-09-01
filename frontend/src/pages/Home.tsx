/* eslint-disable */
﻿import React, { useEffect, useState, useCallback } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";
import {
  Trophy, Calendar, Activity, PlusCircle, RefreshCw, Search,
    Clock, MapPin, ChevronRight, Radio,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

type StatusFilter = "all" | "live" | "upcoming" | "completed";
type FormatFilter = "all" | "T20" | "ODI" | "TEST" | "T10";

const Home: React.FC = () => {
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [formatFilter, setFormatFilter] = useState<FormatFilter>("all");
  const navigate = useNavigate();

  const fetchMatches = useCallback(async () => {
    setLoading(true);
    try {
      const params: any = { size: 100 };
      if (statusFilter !== "all") params.status = statusFilter;
      const res = await api.get("/matches", { params });
      setMatches(res.data.items || []);
    } catch (err) {
      console.error(err);
      setMatches([]);
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchMatches();
    const interval = setInterval(fetchMatches, 30000);
    return () => clearInterval(interval);
  }, [fetchMatches]);

  const filteredMatches = matches.filter((m) => {
    const searchLower = search.toLowerCase();
    const matchesSearch =
      !search ||
      m.title?.toLowerCase().includes(searchLower) ||
      m.team1?.name?.toLowerCase().includes(searchLower) ||
      m.team2?.name?.toLowerCase().includes(searchLower) ||
      m.venue?.toLowerCase().includes(searchLower);
    const matchesFormat = formatFilter === "all" || m.format === formatFilter;
    return matchesSearch && matchesFormat;
  });

  const liveMatches = filteredMatches.filter((m) => m.status === "live");
  const upcomingMatches = filteredMatches.filter((m) => m.status === "upcoming");
  const completedMatches = filteredMatches.filter((m) => m.status === "completed");

  const statusFilters: { label: string; value: StatusFilter; color: string }[] = [
    { label: "All", value: "all", color: "bg-white/10 text-white border-white/20" },
    { label: "🔴 Live", value: "live", color: "bg-red-500/20 text-red-400 border-red-500/30" },
    { label: "Upcoming", value: "upcoming", color: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30" },
    { label: "Completed", value: "completed", color: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30" },
  ];

  const formatFilters: FormatFilter[] = ["all", "T20", "ODI", "TEST", "T10"];

  const MatchCard = ({ match, idx }: { match: any; idx: number }) => (
    <motion.div
      key={match.id}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: Math.min(idx * 0.05, 0.5) }}
    >
      <div onClick={() => navigate(`/match/${match.id}`)} className="block group cursor-pointer">
        <div className={`glass-panel p-6 h-full transition-all duration-300 group-hover:-translate-y-1 rounded-2xl relative overflow-hidden ${
          match.status === "live"
            ? "border-red-500/20 hover:border-red-500/40 group-hover:bg-red-500/5"
            : "border-white/5 group-hover:border-primary/30 group-hover:bg-white/5"
        }`}>
          {match.status === "live" && (
            <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-red-500 via-accent to-red-500 animate-pulse" />
          )}

          <div className="flex justify-between items-start mb-5">
            <div className="flex items-center gap-2">
              <span className={`px-2 py-1 rounded text-[9px] font-black uppercase tracking-widest flex items-center gap-1 ${
                match.status === "live"
                  ? "bg-red-500/20 text-red-400 border border-red-500/30"
                  : match.status === "upcoming"
                  ? "bg-yellow-500/20 text-yellow-400 border border-yellow-500/30"
                  : "bg-white/10 text-slate-400 border border-white/10"
              }`}>
                {match.status === "live" && <Radio size={8} className="animate-pulse" />}
                {match.status}
              </span>
              <span className="text-[9px] font-black text-slate-600 uppercase">{match.format}</span>
            </div>
            <div className="flex items-center gap-1 text-[9px] text-slate-600">
              <MapPin size={9} />
              {match.venue || "Stadium"}
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-full bg-primary/20 flex items-center justify-center font-black text-primary text-xs">
                  {match.team1?.short_name?.[0] || "T1"}
                </div>
                <div>
                  <div className="font-bold text-sm">{match.team1?.name || "Team 1"}</div>
                  <div className="text-[9px] text-slate-500">{match.team1?.short_name}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="text-xl font-black">
                  {match.inn1_score}/{match.inn1_wickets}
                </div>
                <div className="text-[9px] text-slate-500">({match.inn1_overs} ov)</div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-full bg-secondary/20 flex items-center justify-center font-black text-secondary text-xs">
                  {match.team2?.short_name?.[0] || "T2"}
                </div>
                <div>
                  <div className="font-bold text-sm">{match.team2?.name || "Team 2"}</div>
                  <div className="text-[9px] text-slate-500">{match.team2?.short_name}</div>
                </div>
              </div>
              <div className="text-right">
                {match.status === "upcoming" ? (
                  <div className="text-slate-600 font-black text-sm">—</div>
                ) : (
                  <>
                    <div className="text-xl font-black">
                      {match.inn2_score}/{match.inn2_wickets}
                    </div>
                    <div className="text-[9px] text-slate-500">({match.inn2_overs} ov)</div>
                  </>
                )}
              </div>
            </div>
          </div>

          {match.result_description && (
            <div className="mt-4 text-[10px] font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-1.5">
              {match.result_description}
            </div>
          )}

          <div className="mt-5 pt-4 border-t border-white/5 flex items-center justify-between text-[10px] text-slate-500">
            <div className="flex items-center gap-1">
              <Calendar size={11} />
              {match.start_time ? new Date(match.start_time).toLocaleDateString("en-IN", { day: "numeric", month: "short" }) : "Today"}
            </div>
            <div className="flex items-center gap-2">
              <Link
                to={`/scorecard/${match.id}`}
                onClick={(e) => e.stopPropagation()}
                className="px-2 py-1 bg-white/5 hover:bg-primary/20 hover:text-primary border border-white/10 rounded text-[9px] font-black uppercase transition-all"
              >
                Scorecard
              </Link>
              <span className="group-hover:text-primary transition-colors flex items-center gap-1 font-black uppercase">
                Live <Activity size={11} />
              </span>
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );

  return (
    <div className="space-y-10">
      {/* Header */}
      <header className="flex flex-col gap-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-2">
            <h1 className="text-5xl font-black tracking-tight">Match Center</h1>
            <p className="text-slate-400 text-base font-medium">
              Real-time coverage of world-class cricket powered by AI.
            </p>
          </div>
          <div className="flex gap-3">
            <button
              onClick={fetchMatches}
              className="px-4 py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-[11px] font-bold flex items-center gap-2 transition-all"
            >
              <RefreshCw size={13} className={loading ? "animate-spin" : ""} /> Refresh
            </button>
            <Link
              to="/admin"
              className="px-4 py-2 bg-primary hover:bg-primary/90 text-white rounded-xl text-[11px] font-black flex items-center gap-2 shadow-lg shadow-primary/20 transition-all"
            >
              <PlusCircle size={13} /> Admin Console
            </Link>
          </div>
        </div>

        {/* Search + Filters */}
        <div className="flex flex-col md:flex-row gap-4">
          <div className="relative flex-1">
            <Search size={15} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search teams, venues, matches..."
              className="w-full pl-11 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl text-sm font-medium focus:outline-none focus:border-primary/50 transition-all placeholder:text-slate-600"
            />
          </div>

          <div className="flex gap-2 flex-wrap">
            {statusFilters.map((f) => (
              <button
                key={f.value}
                onClick={() => setStatusFilter(f.value)}
                className={`px-3 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest border transition-all ${
                  statusFilter === f.value ? f.color : "bg-white/5 text-slate-500 border-white/10 hover:bg-white/10"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>

          <div className="flex gap-2">
            {formatFilters.map((f) => (
              <button
                key={f}
                onClick={() => setFormatFilter(f)}
                className={`px-3 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest border transition-all ${
                  formatFilter === f
                    ? "bg-primary/20 text-primary border-primary/30"
                    : "bg-white/5 text-slate-500 border-white/10 hover:bg-white/10"
                }`}
              >
                {f === "all" ? "All Formats" : f}
              </button>
            ))}
          </div>
        </div>
      </header>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass-panel h-56 animate-pulse bg-white/5 rounded-2xl" />
          ))}
        </div>
      ) : filteredMatches.length === 0 ? (
        <div className="glass-panel p-16 text-center space-y-6 border-white/5 max-w-2xl mx-auto">
          <div className="p-4 bg-primary/10 rounded-full w-fit mx-auto text-primary">
            <Trophy size={36} />
          </div>
          <div className="space-y-2">
            <h3 className="text-2xl font-black">
              {search ? `No matches found for "${search}"` : "No Matches Found"}
            </h3>
            <p className="text-slate-400 text-sm font-medium">
              {search ? "Try a different search term" : "Start a new match or seed historical data to begin live tracking."}
            </p>
          </div>
          {!search && (
            <Link to="/admin" className="inline-flex px-6 py-3 bg-primary text-white font-black text-xs rounded-xl shadow-lg shadow-primary/20 transition-all hover:bg-primary/90">
              CREATE OR SCORE MATCH
            </Link>
          )}
        </div>
      ) : (
        <div className="space-y-10">
          {/* Featured Live Match */}
          {liveMatches.length > 0 && (
            <section className="space-y-4">
              <div className="flex items-center gap-2">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75" />
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-red-500" />
                </span>
                <h2 className="text-[11px] font-black text-red-400 uppercase tracking-[0.4em]">Live Now</h2>
              </div>

              {/* Featured live match hero card */}
              {liveMatches[0] && (
                <Link to={`/match/${liveMatches[0].id}`} className="block group">
                  <div className="glass-panel p-8 border-red-500/20 hover:border-red-500/40 bg-gradient-to-br from-red-500/5 to-transparent transition-all relative overflow-hidden">
                    <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-red-500 via-accent to-red-500 animate-pulse" />
                    <div className="absolute top-0 right-0 w-64 h-64 bg-red-500/5 rounded-full blur-3xl -mr-32 -mt-32" />
                    <div className="relative z-10 flex flex-col md:flex-row items-center gap-8">
                      <div className="text-center md:text-left flex-1 space-y-2">
                        <div className="text-xs font-black text-red-400 uppercase tracking-widest flex items-center gap-2">
                          <Radio size={10} className="animate-pulse" /> Live • {liveMatches[0].format}
                        </div>
                        <h3 className="text-2xl font-black">{liveMatches[0].title}</h3>
                        <div className="flex items-center gap-2 text-xs text-slate-400 font-medium">
                          <MapPin size={11} /> {liveMatches[0].venue || "Stadium"}
                        </div>
                      </div>
                      <div className="flex items-center gap-8">
                        <div className="text-center">
                          <div className="text-xs font-black text-slate-500 mb-1">{liveMatches[0].team1?.short_name}</div>
                          <div className="text-4xl font-black">{liveMatches[0].inn1_score}/{liveMatches[0].inn1_wickets}</div>
                          <div className="text-xs text-slate-500">({liveMatches[0].inn1_overs})</div>
                        </div>
                        <div className="text-slate-600 font-black text-2xl">VS</div>
                        <div className="text-center">
                          <div className="text-xs font-black text-slate-500 mb-1">{liveMatches[0].team2?.short_name}</div>
                          <div className="text-4xl font-black">{liveMatches[0].inn2_score}/{liveMatches[0].inn2_wickets}</div>
                          <div className="text-xs text-slate-500">({liveMatches[0].inn2_overs})</div>
                        </div>
                      </div>
                      <ChevronRight size={20} className="text-slate-600 group-hover:text-primary transition-colors" />
                    </div>
                  </div>
                </Link>
              )}

              {liveMatches.slice(1).length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                  {liveMatches.slice(1).map((match, idx) => (
                    <MatchCard key={match.id} match={match} idx={idx} />
                  ))}
                </div>
              )}
            </section>
          )}

          {/* Upcoming */}
          {upcomingMatches.length > 0 && (
            <section className="space-y-4">
              <div className="flex items-center gap-2">
                <Clock size={14} className="text-yellow-400" />
                <h2 className="text-[11px] font-black text-yellow-400 uppercase tracking-[0.4em]">Upcoming</h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {upcomingMatches.map((match, idx) => (
                  <MatchCard key={match.id} match={match} idx={idx} />
                ))}
              </div>
            </section>
          )}

          {/* Completed */}
          {completedMatches.length > 0 && (
            <section className="space-y-4">
              <div className="flex items-center gap-2">
                <Trophy size={14} className="text-emerald-400" />
                <h2 className="text-[11px] font-black text-emerald-400 uppercase tracking-[0.4em]">Recent Results</h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {completedMatches.map((match, idx) => (
                  <MatchCard key={match.id} match={match} idx={idx} />
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
};

export default Home;