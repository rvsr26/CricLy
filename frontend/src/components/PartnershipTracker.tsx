import React from "react";
import { motion } from "framer-motion";

interface Partnership {
  wicket_number: number;
  runs: number;
  balls: number;
  batsman1_name: string;
  batsman1_runs: number;
  batsman2_name: string;
  batsman2_runs: number;
  is_ongoing: boolean;
}

interface Props {
  data: Partnership[];
}

const PartnershipTracker: React.FC<Props> = ({ data }) => {
  if (!data || data.length === 0) {
    return <div className="text-center py-6 text-slate-500 text-xs">No partnership data</div>;
  }

  const maxRuns = Math.max(...data.map((p) => p.runs), 1);

  return (
    <div className="space-y-4">
      <h4 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em]">Partnerships</h4>
      <div className="space-y-3">
        {data.map((p, i) => {
          const b1Pct = p.runs > 0 ? (p.batsman1_runs / p.runs) * 100 : 50;
          const totalPct = (p.runs / maxRuns) * 100;
          return (
            <div key={i} className="space-y-1.5">
              <div className="flex justify-between text-[10px] font-bold">
                <span className="text-primary truncate max-w-24">{p.batsman1_name} ({p.batsman1_runs})</span>
                <div className="flex items-center gap-2">
                  <span className="text-white font-black">{p.runs} ({p.balls})</span>
                  {p.is_ongoing && (
                    <span className="px-1.5 py-0.5 bg-emerald-500/20 text-emerald-400 rounded text-[8px] font-black">LIVE</span>
                  )}
                </div>
                <span className="text-secondary truncate max-w-24 text-right">{p.batsman2_name} ({p.batsman2_runs})</span>
              </div>
              <div className="relative h-5 bg-white/5 rounded-full overflow-hidden border border-white/5">
                <motion.div
                  className="absolute left-0 top-0 h-full bg-gradient-to-r from-primary to-primary/60 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${(b1Pct / 100) * totalPct}%` }}
                  transition={{ duration: 0.8, ease: "easeOut", delay: i * 0.1 }}
                />
                <motion.div
                  className="absolute right-0 top-0 h-full bg-gradient-to-l from-secondary to-secondary/60 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${((100 - b1Pct) / 100) * totalPct}%` }}
                  transition={{ duration: 0.8, ease: "easeOut", delay: i * 0.1 }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default PartnershipTracker;