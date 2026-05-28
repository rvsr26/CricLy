import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { Trophy, Calendar, Users, Activity } from 'lucide-react';
import { motion } from 'framer-motion';

const Home = () => {
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMatches = async () => {
      try {
        const res = await api.get('/matches');
        setMatches(res.data.items);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMatches();
  }, []);

  return (
    <div className="space-y-12">
      <header className="space-y-2">
        <h1 className="text-5xl font-black tracking-tight">Match Center</h1>
        <p className="text-slate-400 text-lg">Real-time coverage of world-class cricket powered by AI.</p>
      </header>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map(i => (
            <div key={i} className="glass-panel h-64 animate-pulse bg-white/5" />
          ))}
        </div>
      ) : (
        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {matches.map((match, idx) => (
            <motion.div
              key={match.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
            >
              <Link to={`/match/${match.id}`} className="block group">
                <div className="glass-panel p-6 h-full transition-all group-hover:bg-white/10 group-hover:-translate-y-1 border-white/5 group-hover:border-primary/30">
                  <div className="flex justify-between items-start mb-6">
                    <span className={`px-2 py-1 rounded text-[10px] font-bold uppercase tracking-widest ${
                      match.status === 'live' ? 'bg-red-500/20 text-red-500 animate-pulse' : 'bg-white/10 text-slate-400'
                    }`}>
                      {match.status}
                    </span>
                    <span className="text-xs text-slate-500">{match.format} • {match.venue}</span>
                  </div>

                  <div className="space-y-6">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-primary/20 flex items-center justify-center font-bold text-primary">
                          {match.team1?.short_name?.[0]}
                        </div>
                        <span className="font-bold text-lg">{match.team1?.name}</span>
                      </div>
                      <span className="text-2xl font-black text-white/80">
                        {match.inn1_score}/{match.inn1_wickets}
                      </span>
                    </div>

                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-secondary/20 flex items-center justify-center font-bold text-secondary">
                          {match.team2?.short_name?.[0]}
                        </div>
                        <span className="font-bold text-lg">{match.team2?.name}</span>
                      </div>
                      <span className="text-2xl font-black text-white/80">
                        {match.status === 'upcoming' ? 'v' : `${match.inn2_score}/${match.inn2_wickets}`}
                      </span>
                    </div>
                  </div>

                  <div className="mt-8 pt-4 border-t border-white/5 flex items-center justify-between text-xs text-slate-400">
                    <div className="flex items-center gap-1">
                      <Calendar size={14} />
                      {new Date(match.start_time).toLocaleDateString()}
                    </div>
                    <div className="group-hover:text-primary transition-colors flex items-center gap-1 font-bold">
                      VIEW DETAILS <Activity size={14} />
                    </div>
                  </div>
                </div>
              </Link>
            </motion.div>
          ))}
        </section>
      )}
    </div>
  );
};

export default Home;
