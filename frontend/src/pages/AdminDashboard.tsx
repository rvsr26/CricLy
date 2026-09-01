/* eslint-disable */
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useSelector } from "react-redux";
import { type RootState } from "../store/store";
import api from "../services/api";
import {
  Shield, Plus, Users, Trophy, Play, Activity,
  UserCheck, RefreshCw, Eye, Edit3, UserPlus, Link2, Search,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

type AdminTab = "matches" | "teams" | "players" | "series" | "users" | "audit";

const AdminDashboard = () => {
  const { user } = useSelector((state: RootState) => state.auth);
  const navigate = useNavigate();

  const [activeTab, setActiveTab] = useState<AdminTab>("matches");
  const [loading, setLoading] = useState(true);

  const [matches, setMatches] = useState<any[]>([]);
  const [teams, setTeams] = useState<any[]>([]);
  const [scorers, setScorers] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [players, setPlayers] = useState<any[]>([]);
  const [seriesList, setSeriesList] = useState<any[]>([]);

  // Forms
  const [newMatch, setNewMatch] = useState({ title: "", team1_id: "", team2_id: "", format: "T20", total_overs: 20, venue: "", city: "", assigned_scorer_id: "" });
  const [newTeam, setNewTeam] = useState({ name: "", short_name: "", city: "", primary_color: "#0ea5e9", secondary_color: "#6366f1" });
  const [newPlayer, setNewPlayer] = useState({ name: "", team_id: "", role: "Batsman", batting_style: "Right-handed", bowling_style: "", nationality: "", jersey_number: "" });
  const [newSeries, setNewSeries] = useState({ name: "", short_name: "", format: "T20", season: "", host_country: "", total_matches: 0 });
  const [addMatchToSeries, setAddMatchToSeries] = useState({ series_id: "", match_id: "", match_number: "" });

  // Start match modal
  const [selectedMatchToStart, setSelectedMatchToStart] = useState<any>(null);
  const [team1Players, setTeam1Players] = useState<any[]>([]);
  const [team2Players, setTeam2Players] = useState<any[]>([]);
  const [startData, setStartData] = useState({ toss_winner_id: "", toss_decision: "bat", batting_team_id: "", striker_id: "", non_striker_id: "", current_bowler_id: "" });

  // Player search
  const [playerSearch, setPlayerSearch] = useState("");

  const fetchAll = async () => {
    setLoading(true);
    try {
      const [matchesRes, teamsRes, scorersRes, playersRes, seriesRes] = await Promise.all([
        api.get("/matches"),
        api.get("/teams"),
        api.get("/admin/scorers").catch(() => ({ data: [] })),
        api.get("/players", { params: { size: 200 } }).catch(() => ({ data: { items: [] } })),
        api.get("/series").catch(() => ({ data: { items: [] } })),
      ]);
      setMatches(matchesRes.data.items || []);
      setTeams(teamsRes.data || []);
      setScorers(scorersRes.data || []);
      setPlayers(playersRes.data.items || []);
      setSeriesList(seriesRes.data.items || []);

      if (user?.role === "admin") {
        const [usersRes, auditRes] = await Promise.all([
          api.get("/admin/users").catch(() => ({ data: [] })),
          api.get("/admin/audit-logs").catch(() => ({ data: [] })),
        ]);
        setUsers(usersRes.data || []);
        setAuditLogs(auditRes.data || []);
      }
    } catch (err) {
      console.error("Failed to fetch dashboard data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchAll(); }, []);

  const handleCreateMatch = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/matches", { ...newMatch, assigned_scorer_id: newMatch.assigned_scorer_id || null });
      setNewMatch({ title: "", team1_id: "", team2_id: "", format: "T20", total_overs: 20, venue: "", city: "", assigned_scorer_id: "" });
      await fetchAll();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to create match"); }
  };

  const handleCreateTeam = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/teams", newTeam);
      setNewTeam({ name: "", short_name: "", city: "", primary_color: "#0ea5e9", secondary_color: "#6366f1" });
      await fetchAll();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to create team"); }
  };

  const handleCreatePlayer = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload: any = { ...newPlayer };
      if (payload.jersey_number) payload.jersey_number = parseInt(payload.jersey_number);
      else delete payload.jersey_number;
      await api.post("/teams/" + newPlayer.team_id + "/players", payload);
      setNewPlayer({ name: "", team_id: "", role: "Batsman", batting_style: "Right-handed", bowling_style: "", nationality: "", jersey_number: "" });
      await fetchAll();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to create player"); }
  };

  const handleCreateSeries = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/series", newSeries);
      setNewSeries({ name: "", short_name: "", format: "T20", season: "", host_country: "", total_matches: 0 });
      await fetchAll();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to create series"); }
  };

  const handleAddMatchToSeries = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post(`/series/${addMatchToSeries.series_id}/matches`, {
        match_id: addMatchToSeries.match_id,
        match_number: addMatchToSeries.match_number ? parseInt(addMatchToSeries.match_number) : null,
      });
      setAddMatchToSeries({ series_id: "", match_id: "", match_number: "" });
      alert("Match added to series!");
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to add match to series"); }
  };

  const handleUpdateRole = async (userId: string, newRole: string) => {
    try {
      await api.put(`/admin/users/${userId}/role?role=${newRole}`);
      await fetchAll();
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to update role"); }
  };

  const handleOpenStartModal = async (match: any) => {
    setSelectedMatchToStart(match);
    try {
      const [p1Res, p2Res] = await Promise.all([
        api.get(`/teams/${match.team1_id}/players`).catch(() => ({ data: [] })),
        api.get(`/teams/${match.team2_id}/players`).catch(() => ({ data: [] })),
      ]);
      setTeam1Players(p1Res.data || []);
      setTeam2Players(p2Res.data || []);
      setStartData({
        toss_winner_id: match.team1_id, toss_decision: "bat",
        batting_team_id: match.team1_id,
        striker_id: p1Res.data[0]?.id || "", non_striker_id: p1Res.data[1]?.id || "",
        current_bowler_id: p2Res.data[0]?.id || "",
      });
    } catch (err) { console.error(err); }
  };

  const handleStartMatchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedMatchToStart) return;
    try {
      await api.post(`/matches/${selectedMatchToStart.id}/start`, startData);
      navigate(`/admin/${selectedMatchToStart.id}`);
    } catch (err: any) { alert(err.response?.data?.detail || "Failed to start match"); }
  };

  if (loading) return <div className="h-screen flex items-center justify-center text-primary font-black text-2xl animate-pulse">LOADING DASHBOARD...</div>;

  const tabs: { id: AdminTab; label: string; icon: React.ReactNode; adminOnly?: boolean }[] = [
    { id: "matches", label: "Matches", icon: <Trophy size={14} /> },
    { id: "teams", label: "Teams", icon: <Users size={14} /> },
    { id: "players", label: "Players", icon: <UserPlus size={14} /> },
    { id: "series", label: "Tournaments", icon: <Link2 size={14} /> },
    { id: "users", label: "User RBAC", icon: <UserCheck size={14} />, adminOnly: true },
    { id: "audit", label: "Audit Logs", icon: <Activity size={14} />, adminOnly: true },
  ];

  const filteredPlayers = players.filter(p =>
    !playerSearch || p.name.toLowerCase().includes(playerSearch.toLowerCase()) ||
    p.team?.name?.toLowerCase().includes(playerSearch.toLowerCase())
  );

  const FormInput = ({ label, ...props }: any) => (
    <div className="space-y-1">
      <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest">{label}</label>
      <input {...props} className="w-full bg-white/5 border border-white/10 rounded-xl p-3 text-sm outline-none focus:border-primary transition-colors" />
    </div>
  );

  const FormSelect = ({ label, children, ...props }: any) => (
    <div className="space-y-1">
      <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest">{label}</label>
      <select {...props} className="w-full bg-white/5 border border-white/10 rounded-xl p-3 text-sm outline-none focus:border-primary transition-colors">
        {children}
      </select>
    </div>
  );

  return (
    <div className="space-y-8">
      {/* Header */}
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-4 glass-panel p-8 border-primary/20 rounded-3xl">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-primary/20 rounded-2xl">
            <Shield className="text-primary" size={28} />
          </div>
          <div>
            <h1 className="text-3xl font-black">Admin Console</h1>
            <p className="text-slate-400 text-sm mt-1">
              Logged in as <span className="text-primary font-bold uppercase">{user?.username}</span> ({user?.role})
            </p>
          </div>
        </div>
        <div className="flex gap-3 items-center">
          <div className="grid grid-cols-3 gap-3">
            {[
              { label: "Matches", value: matches.length, color: "text-primary" },
              { label: "Teams", value: teams.length, color: "text-secondary" },
              { label: "Players", value: players.length, color: "text-accent" },
            ].map(stat => (
              <div key={stat.label} className="text-center p-3 bg-white/5 rounded-xl border border-white/5">
                <div className={`text-xl font-black ${stat.color}`}>{stat.value}</div>
                <div className="text-[9px] text-slate-500 font-black uppercase tracking-widest">{stat.label}</div>
              </div>
            ))}
          </div>
          <button onClick={fetchAll} className="p-3 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors">
            <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
          </button>
        </div>
      </header>

      {/* Nav Tabs */}
      <div className="flex gap-2 p-1.5 bg-white/5 rounded-2xl border border-white/5 overflow-x-auto">
        {tabs.filter(t => !t.adminOnly || user?.role === "admin").map((tab) => (
          <button key={tab.id} onClick={() => setActiveTab(tab.id)}
            className={`flex-1 min-w-24 py-3 rounded-xl text-[10px] font-black uppercase tracking-widest flex items-center justify-center gap-1.5 transition-all whitespace-nowrap ${
              activeTab === tab.id ? "bg-primary text-white shadow-lg shadow-primary/30" : "text-slate-400 hover:text-white"
            }`}>
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* ── TAB: MATCHES ── */}
      {activeTab === "matches" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {user?.role === "admin" && (
            <div className="lg:col-span-4 glass-panel p-6 space-y-5 rounded-3xl">
              <h2 className="text-lg font-black flex items-center gap-2"><Plus className="text-primary" size={20} /> New Match</h2>
              <form onSubmit={handleCreateMatch} className="space-y-4">
                <FormInput label="Match Title" type="text" required value={newMatch.title}
                  onChange={(e: any) => setNewMatch({ ...newMatch, title: e.target.value })}
                  placeholder="IPL Final 2025: MI vs CSK" />
                <div className="grid grid-cols-2 gap-3">
                  <FormSelect label="Team 1" required value={newMatch.team1_id}
                    onChange={(e: any) => setNewMatch({ ...newMatch, team1_id: e.target.value })}>
                    <option value="">Select</option>
                    {teams.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
                  </FormSelect>
                  <FormSelect label="Team 2" required value={newMatch.team2_id}
                    onChange={(e: any) => setNewMatch({ ...newMatch, team2_id: e.target.value })}>
                    <option value="">Select</option>
                    {teams.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
                  </FormSelect>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <FormSelect label="Format" value={newMatch.format}
                    onChange={(e: any) => {
                      const overs = { T20: 20, ODI: 50, TEST: 90, T10: 10 }[e.target.value] || 20;
                      setNewMatch({ ...newMatch, format: e.target.value, total_overs: overs });
                    }}>
                    <option value="T20">T20</option>
                    <option value="ODI">ODI</option>
                    <option value="TEST">TEST</option>
                    <option value="T10">T10</option>
                  </FormSelect>
                  <FormInput label="Overs" type="number" value={newMatch.total_overs}
                    onChange={(e: any) => setNewMatch({ ...newMatch, total_overs: parseInt(e.target.value) })} />
                </div>
                <FormInput label="Venue" type="text" value={newMatch.venue}
                  onChange={(e: any) => setNewMatch({ ...newMatch, venue: e.target.value })}
                  placeholder="Wankhede Stadium, Mumbai" />
                <FormSelect label="Assign Scorer" value={newMatch.assigned_scorer_id}
                  onChange={(e: any) => setNewMatch({ ...newMatch, assigned_scorer_id: e.target.value })}>
                  <option value="">No Assigned Scorer</option>
                  {scorers.map((s) => <option key={s.id} value={s.id}>{s.username} ({s.role})</option>)}
                </FormSelect>
                <button type="submit" className="w-full py-3.5 bg-primary text-white font-black rounded-xl hover:bg-primary/90 transition-all shadow-lg shadow-primary/20">
                  CREATE MATCH
                </button>
              </form>
            </div>
          )}

          <div className={`${user?.role === "admin" ? "lg:col-span-8" : "lg:col-span-12"} space-y-4`}>
            <div className="glass-panel p-6 rounded-3xl">
              <h2 className="text-lg font-black mb-6 flex items-center gap-2">
                <Trophy size={18} className="text-primary" /> Matches ({matches.length})
              </h2>
              <div className="space-y-3">
                {matches.map((m) => (
                  <div key={m.id} className="p-4 bg-white/5 border border-white/10 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-4 hover:border-white/20 transition-colors">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-0.5 rounded text-[9px] font-black uppercase ${
                          m.status === "live" ? "bg-red-500/20 text-red-400 animate-pulse" :
                          m.status === "completed" ? "bg-emerald-500/20 text-emerald-400" :
                          "bg-white/10 text-slate-400"}`}>
                          {m.status}
                        </span>
                        <span className="text-[9px] font-black text-slate-600 uppercase">{m.format}</span>
                        <h3 className="font-bold text-sm">{m.title}</h3>
                      </div>
                      <p className="text-xs text-slate-500 font-medium">{m.venue || "Stadium"}</p>
                    </div>
                    <div className="flex gap-2 shrink-0">
                      {m.status === "upcoming" && (
                        <button onClick={() => handleOpenStartModal(m)}
                          className="px-3 py-2 bg-secondary text-white rounded-xl text-[10px] font-black flex items-center gap-1.5 hover:bg-secondary/90 transition-all">
                          <Play size={12} /> START
                        </button>
                      )}
                      {(m.status === "live" || user?.role === "admin") && (
                        <button onClick={() => navigate(`/admin/${m.id}`)}
                          className="px-3 py-2 bg-primary text-white rounded-xl text-[10px] font-black flex items-center gap-1.5 hover:bg-primary/90 transition-all shadow-md shadow-primary/20">
                          <Edit3 size={12} /> SCORE
                        </button>
                      )}
                      <button onClick={() => navigate(`/match/${m.id}`)}
                        className="px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-[10px] font-bold flex items-center gap-1.5 hover:bg-white/10">
                        <Eye size={12} /> VIEW
                      </button>
                    </div>
                  </div>
                ))}
                {matches.length === 0 && (
                  <div className="py-12 text-center text-slate-500 text-sm font-medium">
                    No matches yet. Create one using the form.
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── TAB: TEAMS ── */}
      {activeTab === "teams" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {user?.role === "admin" && (
            <div className="lg:col-span-4 glass-panel p-6 space-y-5 rounded-3xl">
              <h2 className="text-lg font-black flex items-center gap-2"><Plus className="text-primary" size={20} /> New Team</h2>
              <form onSubmit={handleCreateTeam} className="space-y-4">
                <FormInput label="Team Name" type="text" required value={newTeam.name}
                  onChange={(e: any) => setNewTeam({ ...newTeam, name: e.target.value })}
                  placeholder="Royal Challengers" />
                <div className="grid grid-cols-2 gap-3">
                  <FormInput label="Short Name" type="text" required value={newTeam.short_name}
                    onChange={(e: any) => setNewTeam({ ...newTeam, short_name: e.target.value })}
                    placeholder="RCB" />
                  <FormInput label="City" type="text" value={newTeam.city}
                    onChange={(e: any) => setNewTeam({ ...newTeam, city: e.target.value })}
                    placeholder="Bangalore" />
                </div>
                <button type="submit" className="w-full py-3.5 bg-primary text-white font-black rounded-xl hover:bg-primary/90 transition-all shadow-lg shadow-primary/20">
                  CREATE TEAM
                </button>
              </form>
            </div>
          )}

          <div className={`${user?.role === "admin" ? "lg:col-span-8" : "lg:col-span-12"} glass-panel p-6 rounded-3xl space-y-4`}>
            <h2 className="text-lg font-black flex items-center gap-2"><Users size={18} className="text-secondary" /> Teams ({teams.length})</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {teams.map((t) => (
                <div key={t.id} className="p-4 bg-white/5 border border-white/10 rounded-2xl flex items-center gap-4 hover:border-white/20 transition-colors">
                  <div className="w-12 h-12 rounded-full bg-primary/20 flex items-center justify-center font-black text-primary text-lg">
                    {t.short_name?.[0]}
                  </div>
                  <div>
                    <div className="font-bold">{t.name}</div>
                    <div className="text-xs text-slate-500 font-medium">{t.city || "No city"} • {t.short_name}</div>
                    <div className="text-[10px] text-slate-600 mt-1 font-mono">{t.id?.slice(0, 8)}...</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB: PLAYERS ── */}
      {activeTab === "players" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {user?.role === "admin" && (
            <div className="lg:col-span-4 glass-panel p-6 space-y-5 rounded-3xl">
              <h2 className="text-lg font-black flex items-center gap-2"><UserPlus className="text-primary" size={20} /> Add Player</h2>
              <form onSubmit={handleCreatePlayer} className="space-y-4">
                <FormInput label="Player Name" type="text" required value={newPlayer.name}
                  onChange={(e: any) => setNewPlayer({ ...newPlayer, name: e.target.value })}
                  placeholder="Virat Kohli" />
                <FormSelect label="Team" required value={newPlayer.team_id}
                  onChange={(e: any) => setNewPlayer({ ...newPlayer, team_id: e.target.value })}>
                  <option value="">Select Team</option>
                  {teams.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
                </FormSelect>
                <div className="grid grid-cols-2 gap-3">
                  <FormSelect label="Role" value={newPlayer.role}
                    onChange={(e: any) => setNewPlayer({ ...newPlayer, role: e.target.value })}>
                    <option value="Batsman">Batsman</option>
                    <option value="Bowler">Bowler</option>
                    <option value="All-rounder">All-rounder</option>
                    <option value="WK-Batsman">WK-Batsman</option>
                  </FormSelect>
                  <FormInput label="Jersey #" type="number" value={newPlayer.jersey_number}
                    onChange={(e: any) => setNewPlayer({ ...newPlayer, jersey_number: e.target.value })} />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <FormSelect label="Batting Style" value={newPlayer.batting_style}
                    onChange={(e: any) => setNewPlayer({ ...newPlayer, batting_style: e.target.value })}>
                    <option value="Right-handed">Right-handed</option>
                    <option value="Left-handed">Left-handed</option>
                  </FormSelect>
                  <FormInput label="Nationality" type="text" value={newPlayer.nationality}
                    onChange={(e: any) => setNewPlayer({ ...newPlayer, nationality: e.target.value })}
                    placeholder="Indian" />
                </div>
                <FormInput label="Bowling Style (optional)" type="text" value={newPlayer.bowling_style}
                  onChange={(e: any) => setNewPlayer({ ...newPlayer, bowling_style: e.target.value })}
                  placeholder="Right-arm fast" />
                <button type="submit" className="w-full py-3.5 bg-primary text-white font-black rounded-xl hover:bg-primary/90 transition-all shadow-lg shadow-primary/20">
                  ADD PLAYER
                </button>
              </form>
            </div>
          )}

          <div className={`${user?.role === "admin" ? "lg:col-span-8" : "lg:col-span-12"} glass-panel p-6 rounded-3xl space-y-4`}>
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-black flex items-center gap-2"><Users size={18} className="text-accent" /> Players ({players.length})</h2>
              <div className="relative">
                <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                <input value={playerSearch} onChange={(e) => setPlayerSearch(e.target.value)}
                  placeholder="Search players..." className="pl-9 pr-4 py-2 bg-white/5 border border-white/10 rounded-xl text-xs font-medium outline-none focus:border-primary transition-colors w-52" />
              </div>
            </div>
            <div className="space-y-2 max-h-[600px] overflow-y-auto">
              {filteredPlayers.map((p) => (
                <div key={p.id} className="p-3 bg-white/5 border border-white/5 rounded-xl flex items-center justify-between hover:border-white/10 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center text-[10px] font-black text-primary">
                      {p.jersey_number || p.name[0]}
                    </div>
                    <div>
                      <div className="font-bold text-sm">{p.name}</div>
                      <div className="text-[10px] text-slate-500 font-medium">{p.role} • {p.nationality || "—"}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-[9px] font-black text-slate-600 uppercase">{p.team?.short_name || "—"}</span>
                    <button onClick={() => navigate(`/player/${p.id}`)}
                      className="p-1.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-lg transition-colors">
                      <Eye size={12} />
                    </button>
                  </div>
                </div>
              ))}
              {filteredPlayers.length === 0 && (
                <div className="py-8 text-center text-slate-500 text-sm">No players found</div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB: SERIES ── */}
      {activeTab === "series" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {user?.role === "admin" && (
            <div className="lg:col-span-4 space-y-6">
              <div className="glass-panel p-6 rounded-3xl space-y-5">
                <h2 className="text-lg font-black flex items-center gap-2"><Plus className="text-primary" size={20} /> New Series</h2>
                <form onSubmit={handleCreateSeries} className="space-y-4">
                  <FormInput label="Series Name" type="text" required value={newSeries.name}
                    onChange={(e: any) => setNewSeries({ ...newSeries, name: e.target.value })}
                    placeholder="IPL 2025" />
                  <div className="grid grid-cols-2 gap-3">
                    <FormInput label="Short Name" type="text" value={newSeries.short_name}
                      onChange={(e: any) => setNewSeries({ ...newSeries, short_name: e.target.value })}
                      placeholder="IPL25" />
                    <FormSelect label="Format" value={newSeries.format}
                      onChange={(e: any) => setNewSeries({ ...newSeries, format: e.target.value })}>
                      <option value="T20">T20</option>
                      <option value="ODI">ODI</option>
                      <option value="TEST">TEST</option>
                      <option value="T10">T10</option>
                    </FormSelect>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <FormInput label="Season" type="text" value={newSeries.season}
                      onChange={(e: any) => setNewSeries({ ...newSeries, season: e.target.value })}
                      placeholder="2025" />
                    <FormInput label="Total Matches" type="number" value={newSeries.total_matches}
                      onChange={(e: any) => setNewSeries({ ...newSeries, total_matches: parseInt(e.target.value) })} />
                  </div>
                  <FormInput label="Host Country" type="text" value={newSeries.host_country}
                    onChange={(e: any) => setNewSeries({ ...newSeries, host_country: e.target.value })}
                    placeholder="India" />
                  <button type="submit" className="w-full py-3.5 bg-primary text-white font-black rounded-xl hover:bg-primary/90 transition-all shadow-lg shadow-primary/20">
                    CREATE SERIES
                  </button>
                </form>
              </div>

              <div className="glass-panel p-6 rounded-3xl space-y-5">
                <h2 className="text-base font-black flex items-center gap-2"><Link2 className="text-secondary" size={18} /> Add Match to Series</h2>
                <form onSubmit={handleAddMatchToSeries} className="space-y-4">
                  <FormSelect label="Series" required value={addMatchToSeries.series_id}
                    onChange={(e: any) => setAddMatchToSeries({ ...addMatchToSeries, series_id: e.target.value })}>
                    <option value="">Select Series</option>
                    {seriesList.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
                  </FormSelect>
                  <FormSelect label="Match" required value={addMatchToSeries.match_id}
                    onChange={(e: any) => setAddMatchToSeries({ ...addMatchToSeries, match_id: e.target.value })}>
                    <option value="">Select Match</option>
                    {matches.map((m) => <option key={m.id} value={m.id}>{m.title}</option>)}
                  </FormSelect>
                  <FormInput label="Match Number (optional)" type="number" value={addMatchToSeries.match_number}
                    onChange={(e: any) => setAddMatchToSeries({ ...addMatchToSeries, match_number: e.target.value })} />
                  <button type="submit" className="w-full py-3 bg-secondary text-white font-black rounded-xl hover:bg-secondary/90 transition-all">
                    ADD TO SERIES
                  </button>
                </form>
              </div>
            </div>
          )}

          <div className={`${user?.role === "admin" ? "lg:col-span-8" : "lg:col-span-12"} glass-panel p-6 rounded-3xl space-y-4`}>
            <h2 className="text-lg font-black flex items-center gap-2"><Trophy size={18} className="text-primary" /> Series ({seriesList.length})</h2>
            <div className="space-y-3">
              {seriesList.map((s) => (
                <div key={s.id} className="p-4 bg-white/5 border border-white/10 rounded-2xl hover:border-white/20 transition-colors flex items-center justify-between">
                  <div>
                    <div className="font-bold">{s.name}</div>
                    <div className="text-xs text-slate-500 font-medium mt-1">
                      {s.format} • {s.season || "—"} • {s.host_country || "—"} •{" "}
                      <span className={`font-black ${s.status === "ongoing" ? "text-emerald-400" : s.status === "completed" ? "text-slate-400" : "text-yellow-400"}`}>
                        {s.status?.toUpperCase()}
                      </span>
                    </div>
                  </div>
                  <button onClick={() => navigate("/series")}
                    className="px-3 py-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-[10px] font-black flex items-center gap-1.5 transition-all">
                    <Eye size={12} /> VIEW
                  </button>
                </div>
              ))}
              {seriesList.length === 0 && (
                <div className="py-12 text-center text-slate-500 text-sm">No series created yet</div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB: USERS ── */}
      {activeTab === "users" && user?.role === "admin" && (
        <div className="glass-panel p-8 space-y-6 rounded-3xl">
          <h2 className="text-xl font-black flex items-center gap-2">
            <UserCheck className="text-primary" /> User Role Authorization
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-white/10 text-slate-400 uppercase tracking-widest font-black">
                  <th className="p-4 text-left">User</th>
                  <th className="p-4 text-left">Email</th>
                  <th className="p-4 text-left">Role</th>
                  <th className="p-4 text-left">Change Role</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {users.map((u) => (
                  <tr key={u.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="p-4 font-bold flex items-center gap-2">
                      <div className="w-7 h-7 rounded-full bg-primary/20 text-primary flex items-center justify-center font-black text-[10px]">{u.username[0].toUpperCase()}</div>
                      {u.username}
                    </td>
                    <td className="p-4 text-slate-400">{u.email}</td>
                    <td className="p-4">
                      <span className="px-2 py-1 bg-white/10 rounded font-black text-[10px] uppercase text-primary">{u.role}</span>
                    </td>
                    <td className="p-4">
                      <select value={u.role} onChange={(e) => handleUpdateRole(u.id, e.target.value)}
                        className="bg-white/5 border border-white/10 rounded-lg px-3 py-1.5 text-xs outline-none focus:border-primary">
                        <option value="admin">ADMIN</option>
                        <option value="scorer">SCORER</option>
                        <option value="analyst">ANALYST</option>
                        <option value="viewer">VIEWER</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ── TAB: AUDIT ── */}
      {activeTab === "audit" && user?.role === "admin" && (
        <div className="glass-panel p-8 space-y-6 rounded-3xl">
          <h2 className="text-xl font-black flex items-center gap-2"><Activity className="text-accent" /> Security Audit Trail</h2>
          <div className="space-y-2 max-h-[600px] overflow-y-auto">
            {auditLogs.map((log) => (
              <div key={log.id} className="p-4 bg-white/5 border border-white/5 rounded-xl flex items-center justify-between text-xs font-mono hover:border-white/10 transition-colors">
                <div className="flex items-center gap-3">
                  <span className="px-2 py-1 bg-accent/10 border border-accent/20 text-accent rounded font-bold uppercase text-[9px]">{log.action}</span>
                  <span className="font-bold text-white">{log.username} ({log.role})</span>
                  <span className="text-slate-400">• {log.resource_type}:{log.resource_id?.slice(0, 8)}</span>
                </div>
                <div className="text-slate-500 text-[10px]">{new Date(log.timestamp).toLocaleString()}</div>
              </div>
            ))}
            {auditLogs.length === 0 && <div className="py-8 text-center text-slate-500">No audit logs yet</div>}
          </div>
        </div>
      )}

      {/* ── START MATCH MODAL ── */}
      <AnimatePresence>
        {selectedMatchToStart && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/70 backdrop-blur-sm" onClick={() => setSelectedMatchToStart(null)} />
            <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }}
              className="relative glass-panel p-8 max-w-xl w-full space-y-6 border-primary/30 z-10 rounded-3xl">
              <h2 className="text-xl font-black">Start: {selectedMatchToStart.title}</h2>
              <form onSubmit={handleStartMatchSubmit} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <FormSelect label="Toss Winner" value={startData.toss_winner_id}
                    onChange={(e: any) => setStartData({ ...startData, toss_winner_id: e.target.value })}>
                    <option value={selectedMatchToStart.team1_id}>Team 1</option>
                    <option value={selectedMatchToStart.team2_id}>Team 2</option>
                  </FormSelect>
                  <FormSelect label="Toss Decision" value={startData.toss_decision}
                    onChange={(e: any) => setStartData({ ...startData, toss_decision: e.target.value })}>
                    <option value="bat">Bat First</option>
                    <option value="field">Field First</option>
                  </FormSelect>
                </div>
                <FormSelect label="Batting Team (1st Inn)" value={startData.batting_team_id}
                  onChange={(e: any) => setStartData({ ...startData, batting_team_id: e.target.value })}>
                  <option value={selectedMatchToStart.team1_id}>Team 1</option>
                  <option value={selectedMatchToStart.team2_id}>Team 2</option>
                </FormSelect>
                <div className="grid grid-cols-2 gap-4">
                  {[
                    { label: "Opening Striker", key: "striker_id" },
                    { label: "Non-Striker", key: "non_striker_id" },
                  ].map(({ label, key }) => (
                    <FormSelect key={key} label={label} value={(startData as any)[key]}
                      onChange={(e: any) => setStartData({ ...startData, [key]: e.target.value })}>
                      {team1Players.concat(team2Players).map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                    </FormSelect>
                  ))}
                </div>
                <FormSelect label="Opening Bowler" value={startData.current_bowler_id}
                  onChange={(e: any) => setStartData({ ...startData, current_bowler_id: e.target.value })}>
                  {team1Players.concat(team2Players).map((p) => <option key={p.id} value={p.id}>{p.name} ({p.role})</option>)}
                </FormSelect>
                <div className="flex gap-4 pt-2">
                  <button type="button" onClick={() => setSelectedMatchToStart(null)}
                    className="flex-1 py-3 bg-white/5 border border-white/10 rounded-xl font-bold text-sm hover:bg-white/10 transition-colors">
                    CANCEL
                  </button>
                  <button type="submit"
                    className="flex-1 py-3 bg-primary text-white font-black rounded-xl shadow-lg shadow-primary/20 hover:bg-primary/90 transition-all">
                    START & SCORE
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default AdminDashboard;
