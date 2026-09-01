import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../services/api";
import ScorecardTable from "../components/ScorecardTable";
import CommentaryFeed from "../components/CommentaryFeed";
import FallOfWickets from "../components/FallOfWickets";
import PartnershipTracker from "../components/PartnershipTracker";
import WagonWheel from "../components/WagonWheel";
import PitchMap from "../components/PitchMap";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, Activity, MessageSquare, BarChart3,  TrendingUp, Users } from "lucide-react";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  LineChart, Line, Legend,
} from "recharts";

type TabType = "scorecard" | "commentary" | "overs" | "analytics";

const MatchScorecard: React.FC = () => {
  const { id } = useParams();
  const [match, setMatch] = useState<any>(null);
  const [scorecard, setScorecard] = useState<any>(null);
  const [fow, setFow] = useState<any[]>([]);
  const [partnerships, setPartnerships] = useState<any[]>([]);
  const [overSummary, setOverSummary] = useState<any[]>([]);
  const [wormData, setWormData] = useState<any[]>([]);
  const [rrData, setRrData] = useState<any[]>([]);
  const [pitchData, setPitchData] = useState<any[]>([]);
  const [wagonData, setWagonData] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<TabType>("scorecard");
  const [inningsView, setInningsView] = useState<1 | 2>(1);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAll = async () => {
      setLoading(true);
      try {
        const [matchRes, scorecardRes, fowRes, partnershipsRes, overRes, wormRes, rrRes, pitchRes, wagonRes] = await Promise.all([
          api.get(`/matches/${id}`),
          api.get(`/analytics/match/${id}/scorecard`).catch(() => ({ data: { batting: [], bowling: [] } })),
          api.get(`/analytics/match/${id}/fall-of-wickets`).catch(() => ({ data: [] })),
          api.get(`/analytics/match/${id}/partnerships`).catch(() => ({ data: [] })),
          api.get(`/analytics/match/${id}/over-summary`).catch(() => ({ data: [] })),
          api.get(`/analytics/match/${id}/worm`).catch(() => ({ data: { data: [] } })),
          api.get(`/analytics/match/${id}/run-rate`).catch(() => ({ data: { data: [] } })),
          api.get(`/analytics/match/${id}/pitch-map`).catch(() => ({ data: { points: [] } })),
          api.get(`/analytics/match/${id}/wagon-wheel`).catch(() => ({ data: { shots: [] } })),
        ]);
        setMatch(matchRes.data);
        setScorecard(scorecardRes.data);
        setFow(fowRes.data || []);
        setPartnerships(partnershipsRes.data || []);
        setOverSummary(overRes.data || []);
        setWormData(wormRes.data?.data || []);
        setRrData(rrRes.data?.data || []);
        setPitchData(pitchRes.data?.points || []);
        setWagonData(wagonRes.data?.shots || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchAll();
  }, [id]);

  if (loading) return (
    <div className="h-screen flex items-center justify-center">
      <div className="text-primary font-black text-xl animate-pulse tracking-tighter">LOADING SCORECARD...</div>
    </div>
  );

  if (!match) return null;

  const hasInn2 = match.current_innings === 2 || match.status === "completed";
  const team1Name = match.team1?.name || "Team 1";
  const team2Name = match.team2?.name || "Team 2";

  const tabs: { id: TabType; label: string; icon: React.ReactNode }[] = [
    { id: "scorecard", label: "Scorecard", icon: <Users size={14} /> },
    { id: "commentary", label: "Commentary", icon: <MessageSquare size={14} /> },
    { id: "overs", label: "Overs", icon: <Activity size={14} /> },
    { id: "analytics", label: "Analytics", icon: <BarChart3 size={14} /> },
  ];

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link to={`/match/${id}`} className="p-2 bg-white/5 hover:bg-white/10 rounded-xl transition-colors">
          <ArrowLeft size={18} />
        </Link>
        <div>
          <h1 className="text-2xl font-black">{match.title}</h1>
          <p className="text-xs text-slate-400 font-medium uppercase tracking-widest mt-1">
            {match.format} • {match.venue || "Stadium"} • {match.status}
          </p>
        </div>
      </div>

      {/* Score Banner */}
      <div className="glass-panel p-6 bg-gradient-to-br from-surface to-background border-primary/20">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
          <div className="text-center md:text-left space-y-1">
            <div className="text-xs font-black text-slate-500 uppercase tracking-widest">{team1Name}</div>
            <div className="text-4xl font-black">{match.inn1_score}/{match.inn1_wickets}</div>
            <div className="text-sm text-slate-400">({match.inn1_overs} overs)</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-black text-slate-500 tracking-[0.4em]">VS</div>
            {match.result_description && (
              <div className="mt-2 px-3 py-1 bg-primary/10 border border-primary/20 rounded-full text-xs font-black text-primary">
                {match.result_description}
              </div>
            )}
          </div>
          <div className="text-center md:text-right space-y-1">
            <div className="text-xs font-black text-slate-500 uppercase tracking-widest">{team2Name}</div>
            {hasInn2 ? (
              <>
                <div className="text-4xl font-black">{match.inn2_score}/{match.inn2_wickets}</div>
                <div className="text-sm text-slate-400">({match.inn2_overs} overs)</div>
              </>
            ) : (
              <div className="text-lg font-black text-slate-600">Yet to bat</div>
            )}
          </div>
        </div>
      </div>

      {/* Innings Toggle (if 2 innings available) */}
      {hasInn2 && (
        <div className="flex gap-2 p-1.5 bg-white/5 rounded-2xl border border-white/5 w-fit">
          {([1, 2] as const).map((inn) => (
            <button
              key={inn}
              onClick={() => setInningsView(inn)}
              className={`px-6 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${
                inningsView === inn ? "bg-primary text-white shadow-lg shadow-primary/30" : "text-slate-500 hover:text-white"
              }`}
            >
              {inn === 1 ? team1Name : team2Name} Innings
            </button>
          ))}
        </div>
      )}

      {/* Tab Nav */}
      <div className="flex gap-2 p-1.5 bg-white/5 rounded-2xl border border-white/5 overflow-x-auto">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all whitespace-nowrap ${
              activeTab === tab.id ? "bg-primary text-white shadow-xl shadow-primary/30" : "text-slate-500 hover:text-white"
            }`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <AnimatePresence mode="wait">
        {activeTab === "scorecard" && (
          <motion.div key="sc" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="glass-panel p-8 space-y-10">
            <ScorecardTable
              batting={scorecard?.batting || []}
              bowling={scorecard?.bowling || []}
              match={match}
              inningsFilter={inningsView}
            />
            {/* Extras */}
            <div className="pt-4 border-t border-white/5 text-xs text-slate-400 font-medium">
              Extras: {inningsView === 1 ? match.inn1_extras : match.inn2_extras} (w, nb, b, lb)
            </div>
            {/* FOW */}
            <FallOfWickets
              data={fow.filter((f) => f.innings === inningsView)}
            />
            {/* Partnerships */}
            <PartnershipTracker
              data={partnerships.filter((p) => p.innings === inningsView)}
            />
          </motion.div>
        )}

        {activeTab === "commentary" && (
          <motion.div key="comm" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="glass-panel p-8">
            <CommentaryFeed overSummary={overSummary.filter((o) => o.innings === inningsView)} />
          </motion.div>
        )}

        {activeTab === "overs" && (
          <motion.div key="overs" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="glass-panel p-8 space-y-6">
            <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em]">Over-by-Over</h3>
            <div className="space-y-3">
              {overSummary.filter((o) => o.innings === inningsView).map((over: any, i: number) => (
                <div key={i} className="flex items-center gap-4 p-4 bg-white/[0.02] rounded-xl border border-white/5 hover:border-white/10 transition-colors">
                  <div className="w-16 shrink-0">
                    <div className="text-xs font-black">Over {over.over_number}</div>
                    <div className="text-[9px] text-slate-500 font-medium truncate">{over.bowler_name}</div>
                  </div>
                  <div className="flex gap-1.5 flex-1 flex-wrap">
                    {over.balls.map((ball: any, j: number) => (
                      <div
                        key={j}
                        className={`w-8 h-8 rounded-xl flex items-center justify-center text-[10px] font-black border ${
                          ball.is_wicket ? "bg-accent/20 border-accent text-accent" :
                          ball.desc === "6" ? "bg-emerald-500/20 border-emerald-500 text-emerald-400" :
                          ball.desc === "4" ? "bg-primary/20 border-primary text-primary" :
                          ball.event_type === "wide" || ball.event_type === "no_ball" ? "bg-yellow-500/20 border-yellow-500/50 text-yellow-400" :
                          "bg-white/5 border-white/10 text-slate-300"
                        }`}
                      >
                        {ball.desc}
                      </div>
                    ))}
                  </div>
                  <div className="shrink-0 text-right">
                    <div className="text-sm font-black text-primary">{over.runs}</div>
                    {over.wickets > 0 && <div className="text-[10px] font-black text-accent">{over.wickets}W</div>}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {activeTab === "analytics" && (
          <motion.div key="analytics" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Worm Graph */}
            <div className="glass-panel p-6 space-y-4">
              <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em] flex items-center gap-2">
                <TrendingUp size={14} className="text-primary" /> Worm Graph
              </h3>
              <div className="h-52">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={wormData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#ffffff05" />
                    <XAxis dataKey="over" stroke="#475569" fontSize={9} />
                    <YAxis stroke="#475569" fontSize={9} />
                    <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "none", borderRadius: "8px", fontSize: "10px" }} />
                    <Legend />
                    <Line type="monotone" dataKey="inn1_score" name={team1Name} stroke="#0ea5e9" strokeWidth={2} dot={false} />
                    {hasInn2 && <Line type="monotone" dataKey="inn2_score" name={team2Name} stroke="#6366f1" strokeWidth={2} dot={false} />}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Run Rate */}
            <div className="glass-panel p-6 space-y-4">
              <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em] flex items-center gap-2">
                <Activity size={14} className="text-secondary" /> Run Rate Progression
              </h3>
              <div className="h-52">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={rrData}>
                    <defs>
                      <linearGradient id="rrGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#ffffff05" />
                    <XAxis dataKey="over" stroke="#475569" fontSize={9} />
                    <YAxis stroke="#475569" fontSize={9} />
                    <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "none", borderRadius: "8px", fontSize: "10px" }} />
                    <Area type="monotone" dataKey="rr" name="Run Rate" stroke="#6366f1" fill="url(#rrGrad)" strokeWidth={2} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Wagon Wheel */}
            <div className="glass-panel p-6 space-y-4 flex flex-col items-center">
              <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em] w-full">Wagon Wheel</h3>
              <WagonWheel data={wagonData} />
            </div>

            {/* Pitch Map */}
            <div className="glass-panel p-6 space-y-4">
              <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em]">Pitch Map</h3>
              <PitchMap data={pitchData} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default MatchScorecard;