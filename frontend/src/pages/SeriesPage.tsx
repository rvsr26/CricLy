/* eslint-disable */
import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";
import { motion } from "framer-motion";
import { Trophy, Activity, TrendingUp, Users, RefreshCw, ChevronRight, Star } from "lucide-react";

const SeriesPage: React.FC = () => {
  const [seriesList, setSeriesList] = useState<any[]>([]);
  const [selectedSeries, setSelectedSeries] = useState<any>(null);
  const [pointsTable, setPointsTable] = useState<any[]>([]);
  const [topScorers, setTopScorers] = useState<any[]>([]);
  const [topBowlers, setTopBowlers] = useState<any[]>([]);
  const [seriesMatches, setSeriesMatches] = useState<any[]>([]);
  const [records, setRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"table" | "matches" | "batting" | "bowling" | "records">("table");

  useEffect(() => {
    fetchSeries();
  }, []);

  const fetchSeries = async () => {
    setLoading(true);
    try {
      const res = await api.get("/series");
      const items = res.data.items || [];
      setSeriesList(items);
      if (items.length > 0) {
        await selectSeries(items[0]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const selectSeries = async (series: any) => {
    setSelectedSeries(series);
    try {
      const [ptRes, scorerRes, bowlRes, matchRes, recRes] = await Promise.all([
        api.get(`/series/${series.id}/points-table`).catch(() => ({ data: [] })),
        api.get(`/series/${series.id}/stats/batting`).catch(() => ({ data: [] })),
        api.get(`/series/${series.id}/stats/bowling`).catch(() => ({ data: [] })),
        api.get(`/series/${series.id}/matches`).catch(() => ({ data: [] })),
        api.get(`/series/${series.id}/records`).catch(() => ({ data: [] })),
      ]);
      setPointsTable(Array.isArray(ptRes.data) ? ptRes.data : []);
      setTopScorers(Array.isArray(scorerRes.data) ? scorerRes.data : []);
      setTopBowlers(Array.isArray(bowlRes.data) ? bowlRes.data : []);
      setSeriesMatches(Array.isArray(matchRes.data) ? matchRes.data : []);
      setRecords(Array.isArray(recRes.data) ? recRes.data : []);
    } catch (err) {
      console.error(err);
    }
  };

  const getFormBadge = (result: string) => {
    if (result === "W") return "bg-emerald-500/20 text-emerald-400 border-emerald-500/30";
    if (result === "L") return "bg-red-500/20 text-red-400 border-red-500/30";
    if (result === "T") return "bg-yellow-500/20 text-yellow-400 border-yellow-500/30";
    return "bg-white/5 text-slate-500 border-white/10";
  };

  if (loading) return (
    <div className="h-screen flex items-center justify-center text-primary font-black text-xl animate-pulse">
      LOADING SERIES...
    </div>
  );

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-black">Series & Tournaments</h1>
          <p className="text-slate-400 text-sm mt-1 font-medium">Points tables, standings and top performers</p>
        </div>
        <button onClick={fetchSeries} className="p-2 bg-white/5 hover:bg-white/10 rounded-xl transition-colors">
          <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Series List Sidebar */}
        <div className="lg:col-span-3 space-y-3">
          <div className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] mb-4">All Series</div>
          {seriesList.length === 0 ? (
            <div className="glass-panel p-6 text-center">
              <Trophy size={24} className="text-slate-600 mx-auto mb-2" />
              <p className="text-xs text-slate-500 font-medium">No series created yet</p>
              <Link to="/admin" className="mt-3 inline-flex text-[10px] font-black text-primary hover:underline">
                Create from Admin →
              </Link>
            </div>
          ) : (
            seriesList.map((s) => (
              <button
                key={s.id}
                onClick={() => selectSeries(s)}
                className={`w-full text-left p-4 rounded-2xl border transition-all ${
                  selectedSeries?.id === s.id
                    ? "bg-primary/10 border-primary/30 text-white"
                    : "bg-white/[0.02] border-white/5 text-slate-400 hover:bg-white/5 hover:border-white/10"
                }`}
              >
                <div className="font-bold text-sm">{s.name}</div>
                <div className="flex items-center justify-between mt-1">
                  <span className="text-[10px] text-slate-500 font-medium uppercase">{s.format} • {s.status}</span>
                  <span className={`text-[8px] px-2 py-0.5 rounded-full font-black uppercase ${
                    s.status === "ongoing" ? "bg-emerald-500/20 text-emerald-400" :
                    s.status === "completed" ? "bg-slate-500/20 text-slate-400" :
                    "bg-yellow-500/20 text-yellow-400"
                  }`}>{s.status}</span>
                </div>
              </button>
            ))
          )}
        </div>

        {/* Main Content */}
        <div className="lg:col-span-9 space-y-6">
          {selectedSeries ? (
            <>
              {/* Series Header */}
              <div className="glass-panel p-6 bg-gradient-to-br from-surface to-background border-primary/20">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-2xl font-black">{selectedSeries.name}</h2>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-[10px] font-black text-primary uppercase tracking-widest">{selectedSeries.format}</span>
                      {selectedSeries.season && <span className="text-[10px] text-slate-500">{selectedSeries.season}</span>}
                      {selectedSeries.host_country && <span className="text-[10px] text-slate-500">📍 {selectedSeries.host_country}</span>}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-black">{selectedSeries.total_matches}</div>
                    <div className="text-[10px] text-slate-500 font-black uppercase">Matches</div>
                  </div>
                </div>
              </div>

              {/* Tabs */}
              <div className="flex gap-2 p-1.5 bg-white/5 rounded-2xl border border-white/5 overflow-x-auto">
                {[
                  { id: "table", label: "Points Table", icon: <Trophy size={12} /> },
                  { id: "matches", label: "Matches", icon: <Activity size={12} /> },
                  { id: "batting", label: "Top Scorers", icon: <TrendingUp size={12} /> },
                  { id: "bowling", label: "Top Wickets", icon: <Users size={12} /> },
                  { id: "records", label: "Records", icon: <Star size={12} /> },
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

              {/* Points Table */}
              {activeTab === "table" && (
                <div className="glass-panel p-6">
                  {pointsTable.length === 0 ? (
                    <div className="text-center py-8 text-slate-500 text-sm">No completed matches yet</div>
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                            <th className="pb-3 text-left">#</th>
                            <th className="pb-3 text-left">Team</th>
                            <th className="pb-3 text-right">P</th>
                            <th className="pb-3 text-right">W</th>
                            <th className="pb-3 text-right">L</th>
                            <th className="pb-3 text-right">T</th>
                            <th className="pb-3 text-right">NRR</th>
                            <th className="pb-3 text-right">Pts</th>
                            <th className="pb-3 text-right">Form</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-white/[0.03]">
                          {pointsTable.map((row, i) => (
                            <motion.tr key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.05 }}
                              className="group hover:bg-white/[0.02] transition-colors">
                              <td className="py-3 pr-3">
                                <span className={`text-xs font-black ${i === 0 ? "text-primary" : i === 1 ? "text-slate-400" : "text-slate-600"}`}>
                                  {row.position}
                                </span>
                              </td>
                              <td className="py-3 pr-4">
                                <div className="flex items-center gap-2">
                                  <div className="w-7 h-7 rounded-full bg-primary/20 flex items-center justify-center text-[10px] font-black text-primary">
                                    {row.team_short?.[0] || "?"}
                                  </div>
                                  <span className="font-bold text-white">{row.team_name}</span>
                                </div>
                              </td>
                              <td className="py-3 text-right text-slate-400">{row.played}</td>
                              <td className="py-3 text-right text-emerald-400 font-bold">{row.won}</td>
                              <td className="py-3 text-right text-red-400 font-bold">{row.lost}</td>
                              <td className="py-3 text-right text-yellow-400">{row.tied}</td>
                              <td className={`py-3 text-right font-bold text-xs ${row.nrr >= 0 ? "text-emerald-400" : "text-red-400"}`}>
                                {row.nrr >= 0 ? "+" : ""}{row.nrr.toFixed(3)}
                              </td>
                              <td className="py-3 text-right">
                                <span className="text-lg font-black text-primary">{row.points}</span>
                              </td>
                              <td className="py-3 text-right">
                                <div className="flex gap-1 justify-end">
                                  {(row.form || []).map((f: string, j: number) => (
                                    <span key={j} className={`w-5 h-5 rounded-full text-[9px] font-black flex items-center justify-center border ${getFormBadge(f)}`}>
                                      {f}
                                    </span>
                                  ))}
                                </div>
                              </td>
                            </motion.tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              )}

              {/* Matches */}
              {activeTab === "matches" && (
                <div className="space-y-3">
                  {seriesMatches.length === 0 ? (
                    <div className="glass-panel p-8 text-center text-slate-500 text-sm">No matches added to this series</div>
                  ) : (
                    seriesMatches.map((match: any, i: number) => (
                      <Link key={i} to={`/match/${match.id}`} className="block">
                        <div className="glass-panel p-5 border-white/5 hover:border-primary/30 hover:bg-white/5 transition-all flex items-center justify-between">
                          <div>
                            <div className="font-bold text-sm">{match.title}</div>
                            <div className="text-[10px] text-slate-500 font-medium mt-1">
                              {match.format} • {match.venue || "Stadium"} •{" "}
                              <span className={match.status === "live" ? "text-red-400 font-black animate-pulse" : ""}>{match.status?.toUpperCase()}</span>
                            </div>
                          </div>
                          <div className="flex items-center gap-4">
                            <div className="text-right">
                              <div className="text-sm font-black">{match.inn1_score}/{match.inn1_wickets}</div>
                              <div className="text-xs text-slate-500">vs {match.inn2_score}/{match.inn2_wickets}</div>
                            </div>
                            <ChevronRight size={16} className="text-slate-600" />
                          </div>
                        </div>
                      </Link>
                    ))
                  )}
                </div>
              )}

              {/* Top Scorers */}
              {activeTab === "batting" && (
                <div className="glass-panel p-6">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                        <th className="pb-3 text-left">#</th>
                        <th className="pb-3 text-left">Batter</th>
                        <th className="pb-3 text-right">Inn</th>
                        <th className="pb-3 text-right">Runs</th>
                        <th className="pb-3 text-right">Balls</th>
                        <th className="pb-3 text-right">4s</th>
                        <th className="pb-3 text-right">6s</th>
                        <th className="pb-3 text-right">SR</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.03]">
                      {topScorers.map((row: any, i: number) => (
                        <motion.tr key={i} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.04 }}>
                          <td className="py-3 text-slate-600 font-black text-xs">{i + 1}</td>
                          <td className="py-3 font-bold">
                            <Link to={`/player/${row.player_id}`} className="hover:text-primary transition-colors">
                              {row.player_name}
                            </Link>
                          </td>
                          <td className="py-3 text-right text-slate-400">{row.innings}</td>
                          <td className="py-3 text-right font-black text-primary">{row.runs}</td>
                          <td className="py-3 text-right text-slate-400">{row.balls}</td>
                          <td className="py-3 text-right text-primary font-bold">{row.fours}</td>
                          <td className="py-3 text-right text-accent font-bold">{row.sixes}</td>
                          <td className="py-3 text-right font-black text-xs">{row.strike_rate.toFixed(1)}</td>
                        </motion.tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {/* Top Wicket Takers */}
              {activeTab === "bowling" && (
                <div className="glass-panel p-6">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                        <th className="pb-3 text-left">#</th>
                        <th className="pb-3 text-left">Bowler</th>
                        <th className="pb-3 text-right">Inn</th>
                        <th className="pb-3 text-right">Wkts</th>
                        <th className="pb-3 text-right">Runs</th>
                        <th className="pb-3 text-right">Overs</th>
                        <th className="pb-3 text-right">Eco</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.03]">
                      {topBowlers.map((row: any, i: number) => (
                        <motion.tr key={i} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.04 }}>
                          <td className="py-3 text-slate-600 font-black text-xs">{i + 1}</td>
                          <td className="py-3 font-bold">
                            <Link to={`/player/${row.player_id}`} className="hover:text-secondary transition-colors">
                              {row.player_name}
                            </Link>
                          </td>
                          <td className="py-3 text-right text-slate-400">{row.innings}</td>
                          <td className="py-3 text-right font-black text-accent text-base">{row.wickets}</td>
                          <td className="py-3 text-right font-bold">{row.runs}</td>
                          <td className="py-3 text-right text-slate-400">{row.overs}</td>
                          <td className="py-3 text-right font-black text-xs text-emerald-400">{row.economy.toFixed(2)}</td>
                        </motion.tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {/* Records */}
              {activeTab === "records" && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {records.length === 0 ? (
                    <div className="col-span-1 md:col-span-2 glass-panel p-8 text-center text-slate-500 text-sm">
                      No records found for this tournament
                    </div>
                  ) : (
                    records.map((rec: any, i: number) => (
                      <motion.div key={i} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
                        className="glass-panel p-5 border-white/5 bg-gradient-to-br from-white/[0.02] to-transparent">
                        <div className="flex items-start justify-between">
                          <div>
                            <div className="text-[10px] font-black text-primary uppercase tracking-[0.2em]">
                              {rec.record_type.replace(/_/g, ' ')}
                            </div>
                            <div className="mt-2 text-3xl font-black text-white">{rec.record_value}</div>
                            {rec.description && (
                              <div className="text-xs text-slate-400 mt-1 font-medium">{rec.description}</div>
                            )}
                          </div>
                          <div className="text-right">
                            {rec.player ? (
                              <Link to={`/player/${rec.player.id}`} className="hover:text-primary transition-colors block">
                                <div className="font-bold text-sm">{rec.player.name}</div>
                                <div className="text-[10px] text-slate-500 uppercase">{rec.player.role}</div>
                              </Link>
                            ) : rec.team ? (
                              <div className="font-bold text-sm text-secondary">{rec.team.name}</div>
                            ) : null}
                          </div>
                        </div>
                      </motion.div>
                    ))
                  )}
                </div>
              )}
            </>
          ) : (
            <div className="glass-panel p-16 text-center space-y-4">
              <Trophy size={36} className="text-slate-600 mx-auto" />
              <p className="text-slate-500 font-medium">Select a series to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SeriesPage;