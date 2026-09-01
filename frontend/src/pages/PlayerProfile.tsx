/* eslint-disable */
import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../services/api";
import { motion } from "framer-motion";
import { ArrowLeft, Activity, BarChart3, Star, TrendingUp, Zap } from "lucide-react";
import {
  RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, Tooltip,
} from "recharts";
import PitchMap from "../components/PitchMap";

const PlayerProfile: React.FC = () => {
  const { id } = useParams();
  const [player, setPlayer] = useState<any>(null);
  const [battingStats, setBattingStats] = useState<any>(null);
  const [bowlingStats, setBowlingStats] = useState<any>(null);
  const [heatmap, setHeatmap] = useState<any[]>([]);
  const [fantasyPoints, setFantasyPoints] = useState<any>(null);
  const [tournaments, setTournaments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"batting" | "bowling" | "heatmap" | "fantasy" | "tournaments">("batting");

  useEffect(() => {
    const fetchAll = async () => {
      setLoading(true);
      try {
        const [playerRes, batRes, bowlRes, heatRes, fantRes, tournRes] = await Promise.all([
          api.get(`/players/${id}`),
          api.get(`/players/${id}/batting-stats`).catch(() => ({ data: null })),
          api.get(`/players/${id}/bowling-stats`).catch(() => ({ data: null })),
          api.get(`/players/${id}/heatmap`).catch(() => ({ data: [] })),
          api.get(`/players/${id}/fantasy-points`).catch(() => ({ data: null })),
          api.get(`/players/${id}/tournament-stats`).catch(() => ({ data: [] })),
        ]);
        setPlayer(playerRes.data);
        setBattingStats(batRes.data);
        setBowlingStats(bowlRes.data);
        setHeatmap(Array.isArray(heatRes.data) ? heatRes.data : []);
        setFantasyPoints(fantRes.data);
        setTournaments(Array.isArray(tournRes.data) ? tournRes.data : []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchAll();
  }, [id]);

  if (loading) return (
    <div className="h-screen flex items-center justify-center text-primary font-black text-xl animate-pulse">
      LOADING PLAYER...
    </div>
  );

  if (!player) return null;

  const getRoleColor = (role: string) => {
    if (role.includes("Bowler")) return "text-secondary border-secondary bg-secondary/10";
    if (role.includes("Batsman")) return "text-primary border-primary bg-primary/10";
    if (role.includes("All")) return "text-emerald-400 border-emerald-500 bg-emerald-500/10";
    if (role.includes("WK")) return "text-yellow-400 border-yellow-500 bg-yellow-500/10";
    return "text-slate-400 border-white/20 bg-white/5";
  };

  const radarData = battingStats ? [
    { stat: "Avg", value: Math.min(battingStats.average || 0, 100) },
    { stat: "SR", value: Math.min((battingStats.strike_rate || 0) / 2, 100) },
    { stat: "50s", value: Math.min((battingStats.fifties || 0) * 10, 100) },
    { stat: "100s", value: Math.min((battingStats.hundreds || 0) * 20, 100) },
    { stat: "Bdry%", value: battingStats.balls > 0 ? Math.min(((battingStats.fours + battingStats.sixes) / battingStats.balls * 100), 100) : 0 },
  ] : [];

  return (
    <div className="space-y-8 max-w-5xl mx-auto">
      {/* Back */}
      <Link to="/scores" className="flex items-center gap-2 text-xs font-bold text-slate-400 hover:text-white transition-colors">
        <ArrowLeft size={14} /> Back to Matches
      </Link>

      {/* Player Header */}
      <div className="glass-panel p-8 bg-gradient-to-br from-surface to-background border-primary/20 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl -mr-32 -mt-32" />
        <div className="flex flex-col md:flex-row items-start md:items-center gap-8 relative z-10">
          <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-primary/30 to-secondary/30 flex items-center justify-center text-3xl font-black text-white border border-primary/30">
            {player.name[0]}
          </div>
          <div className="flex-1 space-y-2">
            <h1 className="text-3xl font-black">{player.name}</h1>
            <div className="flex flex-wrap gap-2">
              <span className={`px-3 py-1 rounded-full text-[10px] font-black uppercase border ${getRoleColor(player.role)}`}>
                {player.role}
              </span>
              {player.nationality && (
                <span className="px-3 py-1 rounded-full text-[10px] font-black uppercase border border-white/10 bg-white/5 text-slate-400">
                  {player.nationality}
                </span>
              )}
              {player.batting_style && (
                <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase border border-white/5 bg-white/5 text-slate-500">
                  {player.batting_style}
                </span>
              )}
            </div>
            {player.team && (
              <div className="text-sm text-slate-400 font-medium">
                🏏 {player.team.name}
              </div>
            )}
          </div>
          {fantasyPoints && (
            <div className="glass-panel p-4 border-accent/30 text-center">
              <div className="text-[10px] font-black text-accent uppercase tracking-widest mb-1">Fantasy Pts</div>
              <div className="text-3xl font-black text-accent">{fantasyPoints.total_points}</div>
            </div>
          )}
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {battingStats && [
          { label: "Matches", value: battingStats.matches, icon: "🏟" },
          { label: "Runs", value: battingStats.runs, icon: "🏏" },
          { label: "Avg", value: battingStats.average?.toFixed(1), icon: "📊" },
          { label: "Highest", value: battingStats.highest, icon: "⭐" },
        ].map((stat) => (
          <motion.div key={stat.label} whileHover={{ scale: 1.02 }}
            className="glass-panel p-5 border-white/5 text-center space-y-2">
            <div className="text-xl">{stat.icon}</div>
            <div className="text-2xl font-black">{stat.value ?? "—"}</div>
            <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest">{stat.label}</div>
          </motion.div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex gap-2 p-1.5 bg-white/5 rounded-2xl border border-white/5 overflow-x-auto">
        {[
          { id: "batting", label: "Batting", icon: <TrendingUp size={12} /> },
          { id: "bowling", label: "Bowling", icon: <Activity size={12} /> },
          { id: "heatmap", label: "Heatmap", icon: <BarChart3 size={12} /> },
          { id: "fantasy", label: "Fantasy", icon: <Star size={12} /> },
          { id: "tournaments", label: "Tournaments", icon: <Trophy size={12} /> },
        ].map((tab) => (
          <button key={tab.id} onClick={() => setActiveTab(tab.id as any)}
            className={`flex items-center gap-1.5 px-5 py-2.5 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all whitespace-nowrap ${
              activeTab === tab.id ? "bg-primary text-white shadow-xl shadow-primary/30" : "text-slate-500 hover:text-white"
            }`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="glass-panel p-8">
        {activeTab === "batting" && battingStats && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-start">
            <div className="space-y-4">
              {[
                ["Innings", battingStats.innings],
                ["Runs", battingStats.runs],
                ["Balls Faced", battingStats.balls],
                ["Not Outs", battingStats.not_outs],
                ["Average", battingStats.average?.toFixed(2)],
                ["Strike Rate", battingStats.strike_rate?.toFixed(2)],
                ["Fours", battingStats.fours],
                ["Sixes", battingStats.sixes],
                ["Fifties", battingStats.fifties],
                ["Hundreds", battingStats.hundreds],
                ["Highest", battingStats.highest],
              ].map(([label, value]) => (
                <div key={label} className="flex justify-between items-center py-2 border-b border-white/5">
                  <span className="text-xs text-slate-500 font-bold uppercase tracking-wider">{label}</span>
                  <span className="text-sm font-black">{value ?? "—"}</span>
                </div>
              ))}
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={radarData}>
                  <PolarGrid stroke="rgba(255,255,255,0.05)" />
                  <PolarAngleAxis dataKey="stat" tick={{ fill: "#64748b", fontSize: 10 }} />
                  <Radar name="Player" dataKey="value" stroke="#0ea5e9" fill="#0ea5e9" fillOpacity={0.2} />
                  <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "none", borderRadius: "8px", fontSize: "10px" }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === "bowling" && bowlingStats && (
          <div className="space-y-4">
            {[
              ["Innings", bowlingStats.innings],
              ["Overs", bowlingStats.overs],
              ["Runs", bowlingStats.runs],
              ["Wickets", bowlingStats.wickets],
              ["Average", bowlingStats.average?.toFixed(2)],
              ["Economy", bowlingStats.economy?.toFixed(2)],
              ["Strike Rate", bowlingStats.strike_rate?.toFixed(2)],
              ["5-Wicket Hauls", bowlingStats.five_wickets],
              ["Best Bowling", bowlingStats.best_bowling],
            ].map(([label, value]) => (
              <div key={label} className="flex justify-between items-center py-2 border-b border-white/5">
                <span className="text-xs text-slate-500 font-bold uppercase tracking-wider">{label}</span>
                <span className="text-sm font-black">{value ?? "—"}</span>
              </div>
            ))}
          </div>
        )}

        {activeTab === "heatmap" && (
          <div className="flex justify-center">
            <PitchMap data={heatmap} />
          </div>
        )}

        {activeTab === "fantasy" && fantasyPoints && (
          <div className="space-y-6">
            <div className="text-center p-8 bg-accent/5 rounded-2xl border border-accent/20">
              <div className="text-[10px] font-black text-accent uppercase tracking-[0.4em]">Total Fantasy Points</div>
              <div className="text-6xl font-black text-accent mt-2">{fantasyPoints.total_points}</div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              {[
                { label: "Batting Pts", value: fantasyPoints.batting_pts, color: "text-primary" },
                { label: "Bowling Pts", value: fantasyPoints.bowling_pts, color: "text-secondary" },
                { label: "Runs", value: fantasyPoints.runs, color: "text-white" },
                { label: "Wickets", value: fantasyPoints.wickets, color: "text-accent" },
              ].map((item) => (
                <div key={item.label} className="glass-panel p-4 border-white/5 text-center">
                  <div className={`text-2xl font-black ${item.color}`}>{item.value}</div>
                  <div className="text-[10px] text-slate-500 font-black uppercase tracking-widest mt-1">{item.label}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Tournaments */}
        {activeTab === "tournaments" && (
          <div className="space-y-4">
            {tournaments.length === 0 ? (
              <div className="text-center py-8 text-slate-500 text-sm">No tournament stats found for this player</div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                      <th className="pb-3 text-left">Tournament</th>
                      <th className="pb-3 text-right">Runs</th>
                      <th className="pb-3 text-right">Avg</th>
                      <th className="pb-3 text-right">SR</th>
                      <th className="pb-3 text-right">Wickets</th>
                      <th className="pb-3 text-right">Eco</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/[0.03]">
                    {tournaments.map((t: any, i: number) => (
                      <motion.tr key={i} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.05 }}
                        className="hover:bg-white/[0.02] transition-colors">
                        <td className="py-4">
                          <Link to={`/series`} className="font-bold hover:text-primary transition-colors">
                            {t.series?.name || "Unknown Series"}
                          </Link>
                        </td>
                        <td className="py-4 text-right font-black text-primary">{t.runs > 0 ? t.runs : "-"}</td>
                        <td className="py-4 text-right text-slate-400">{t.runs > 0 ? t.average.toFixed(1) : "-"}</td>
                        <td className="py-4 text-right font-black text-xs">{t.runs > 0 ? t.strike_rate.toFixed(1) : "-"}</td>
                        <td className="py-4 text-right font-black text-secondary text-base">{t.wickets > 0 ? t.wickets : "-"}</td>
                        <td className="py-4 text-right text-emerald-400 font-bold">{t.wickets > 0 ? t.economy.toFixed(2) : "-"}</td>
                      </motion.tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default PlayerProfile;