import React, { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { type RootState, logout, toggleTheme } from "../store/store";
import {
  LayoutDashboard, LogOut, Zap, Activity, BarChart3, Trophy,
   Sun, Moon, Bell,  Radio, Menu, X
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const Navbar = () => {
  const { isAuthenticated, user } = useSelector((state: RootState) => state.auth);
  const { mode } = useSelector((state: RootState) => state.theme);
  const alertCount = useSelector((state: RootState) => state.notifications.alerts.length);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [showAlerts, setShowAlerts] = useState(false);

  const alerts = useSelector((state: RootState) => state.notifications.alerts);

  const handleLogout = () => {
    dispatch(logout());
    navigate("/login");
    setMobileOpen(false);
  };

  const navLinks = [
    { to: "/scores", label: "Live Hub", icon: <Activity size={14} /> },
    { to: "/series", label: "Tournaments", icon: <Trophy size={14} /> },
    { to: "/analytics", label: "Analytics", icon: <BarChart3 size={14} /> },
  ];

  const isActive = (path: string) => location.pathname === path;

  return (
    <>
      <nav className="fixed top-0 left-0 right-0 z-50 px-6 py-4">
        <div className="max-w-7xl mx-auto glass-panel px-6 py-3 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 group shrink-0">
            <div className="p-2 bg-primary/20 rounded-lg group-hover:bg-primary/30 transition-colors">
              <Zap className="text-primary fill-primary" size={20} />
            </div>
            <span className="text-2xl font-black tracking-tighter gradient-text">CRICPULSE</span>
          </Link>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-8 text-[11px] font-bold uppercase tracking-widest text-slate-400">
            {navLinks.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={`hover:text-primary transition-colors flex items-center gap-2 pb-1 ${
                  isActive(link.to) ? "text-primary border-b-2 border-primary" : ""
                }`}
              >
                {link.icon} {link.label}
              </Link>
            ))}

            {/* Live indicator */}
            <div className="flex items-center gap-1.5 text-red-400">
              <Radio size={10} className="animate-pulse" />
              <span className="text-[10px]">Live</span>
            </div>

            {(user?.role === "admin" || user?.role === "scorer") && (
              <Link
                to="/admin"
                className={`text-accent hover:opacity-80 transition-opacity flex items-center gap-2 ${isActive("/admin") ? "opacity-100" : ""}`}
              >
                <LayoutDashboard size={14} /> Scoring
              </Link>
            )}
          </div>

          <div className="flex items-center gap-3">
            {/* Theme Toggle */}
            <button
              onClick={() => dispatch(toggleTheme())}
              className="p-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors text-slate-400"
            >
              {mode === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            </button>

            {/* Alerts Bell */}
            <div className="relative">
              <button
                onClick={() => setShowAlerts(!showAlerts)}
                className="relative p-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors text-slate-400"
              >
                <Bell size={16} />
                {alertCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 bg-accent rounded-full text-[9px] font-black text-white flex items-center justify-center">
                    {alertCount > 9 ? "9+" : alertCount}
                  </span>
                )}
              </button>

              <AnimatePresence>
                {showAlerts && (
                  <motion.div
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 8 }}
                    className="absolute right-0 top-12 w-80 glass-panel p-4 space-y-3 border-white/10 shadow-2xl z-50"
                  >
                    <div className="flex justify-between items-center">
                      <h4 className="text-xs font-black uppercase tracking-widest">Score Alerts</h4>
                      <button onClick={() => setShowAlerts(false)} className="p-1 hover:bg-white/10 rounded">
                        <X size={12} />
                      </button>
                    </div>
                    {alerts.length === 0 ? (
                      <p className="text-xs text-slate-500 py-4 text-center font-medium">No alerts yet. Subscribe to a match!</p>
                    ) : (
                      alerts.slice(0, 5).map((alert) => (
                        <div key={alert.id} className="p-3 bg-white/5 rounded-xl border border-white/5 text-xs font-medium">
                          <div className="text-white">{alert.message}</div>
                          <div className="text-slate-500 mt-1 text-[10px]">{new Date(alert.timestamp).toLocaleTimeString()}</div>
                        </div>
                      ))
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 bg-emerald-500/10 border border-emerald-500/20 rounded-full text-[10px] font-bold text-emerald-400 uppercase tracking-wider">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              LOCAL
            </div>

            {isAuthenticated ? (
              <div className="flex items-center gap-3">
                <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 bg-white/5 rounded-full border border-white/10">
                  <div className="w-5 h-5 rounded-full bg-primary/20 flex items-center justify-center text-[10px] text-primary font-black">
                    {user?.username[0].toUpperCase()}
                  </div>
                  <span className="text-[10px] uppercase tracking-widest font-bold">{user?.username}</span>
                </div>
                <button onClick={handleLogout} className="p-2 hover:bg-accent/10 rounded-full transition-colors text-slate-400 hover:text-accent">
                  <LogOut size={18} />
                </button>
              </div>
            ) : (
              <Link to="/login" className="px-6 py-2 bg-primary hover:bg-primary/90 text-white text-xs font-black rounded-xl transition-all shadow-lg shadow-primary/20">
                SIGN IN
              </Link>
            )}

            {/* Mobile Menu Button */}
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="md:hidden p-2 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors"
            >
              {mobileOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>
        </div>

        {/* Mobile Nav */}
        <AnimatePresence>
          {mobileOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="md:hidden max-w-7xl mx-auto glass-panel mt-2 px-4 py-4 space-y-2 border-white/10"
            >
              {navLinks.map((link) => (
                <Link
                  key={link.to}
                  to={link.to}
                  onClick={() => setMobileOpen(false)}
                  className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all text-sm font-bold ${
                    isActive(link.to) ? "bg-primary/10 text-primary" : "text-slate-400 hover:bg-white/5"
                  }`}
                >
                  {link.icon} {link.label}
                </Link>
              ))}
              {(user?.role === "admin" || user?.role === "scorer") && (
                <Link to="/admin" onClick={() => setMobileOpen(false)}
                  className="flex items-center gap-3 px-4 py-3 rounded-xl text-accent text-sm font-bold hover:bg-white/5">
                  <LayoutDashboard size={14} /> Admin
                </Link>
              )}
              {isAuthenticated && (
                <button onClick={handleLogout}
                  className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-slate-400 text-sm font-bold hover:bg-red-500/10 hover:text-red-400">
                  <LogOut size={14} /> Sign Out
                </button>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </nav>
    </>
  );
};

export default Navbar;