/* eslint-disable */
﻿import React from "react";
import { motion } from "framer-motion";

interface BattingRow {
  player_name: string;
  runs: number;
  balls: number;
  fours: number;
  sixes: number;
  strike_rate: number;
  out: boolean;
  how_out?: string;
  innings: number;
}

interface BowlingRow {
  player_name: string;
  overs: number;
  runs: number;
  wickets: number;
  wides: number;
  no_balls: number;
  economy: number;
  innings: number;
}

interface Props {
  batting: BattingRow[];
  bowling: BowlingRow[];
  match: any;
  inningsFilter?: 1 | 2;
}

const ScorecardTable: React.FC<Props> = ({ batting, bowling, match, inningsFilter }) => {
  const filterInnings = (data: any[]) =>
    inningsFilter ? data.filter((r) => r.innings === inningsFilter) : data;

  const batData = filterInnings(batting);
  const bowlData = filterInnings(bowling);

  const getSRColor = (sr: number) => {
    if (sr >= 200) return "text-emerald-400";
    if (sr >= 150) return "text-primary";
    if (sr >= 100) return "text-slate-300";
    if (sr < 75) return "text-red-400";
    return "text-slate-400";
  };

  const getEcoColor = (eco: number) => {
    if (eco <= 6) return "text-emerald-400";
    if (eco <= 8) return "text-primary";
    if (eco <= 10) return "text-yellow-400";
    return "text-red-400";
  };

  return (
    <div className="space-y-8">
      {/* Batting Scorecard */}
      <div>
        <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em] mb-4 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-primary" /> Batting
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                <th className="pb-3 text-left">Batter</th>
                <th className="pb-3 text-right">R</th>
                <th className="pb-3 text-right">B</th>
                <th className="pb-3 text-right">4s</th>
                <th className="pb-3 text-right">6s</th>
                <th className="pb-3 text-right">SR</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.03]">
              {batData.map((row, i) => (
                <motion.tr
                  key={i}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.04 }}
                  className="group"
                >
                  <td className="py-3 pr-4">
                    <div className="font-bold text-white group-hover:text-primary transition-colors">
                      {row.player_name}
                      {!row.out && (
                        <span className="ml-1 text-primary font-black">*</span>
                      )}
                    </div>
                    {row.how_out && (
                      <div className="text-[10px] text-slate-500 font-medium mt-0.5">
                        {row.how_out}
                      </div>
                    )}
                    {!row.out && (
                      <div className="text-[10px] text-emerald-500 font-bold mt-0.5">
                        not out
                      </div>
                    )}
                  </td>
                  <td className="py-3 text-right">
                    <span className="text-lg font-black">{row.runs}</span>
                  </td>
                  <td className="py-3 text-right text-slate-400 font-medium">
                    {row.balls}
                  </td>
                  <td className="py-3 text-right text-primary font-bold">
                    {row.fours}
                  </td>
                  <td className="py-3 text-right text-accent font-bold">
                    {row.sixes}
                  </td>
                  <td className={`py-3 text-right font-black text-sm ${getSRColor(row.strike_rate)}`}>
                    {row.strike_rate.toFixed(1)}
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Bowling Scorecard */}
      <div>
        <h3 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em] mb-4 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-secondary" /> Bowling
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] border-b border-white/5">
                <th className="pb-3 text-left">Bowler</th>
                <th className="pb-3 text-right">O</th>
                <th className="pb-3 text-right">R</th>
                <th className="pb-3 text-right">W</th>
                <th className="pb-3 text-right">Wd</th>
                <th className="pb-3 text-right">Nb</th>
                <th className="pb-3 text-right">Eco</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.03]">
              {bowlData.map((row, i) => (
                <motion.tr
                  key={i}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.04 }}
                  className="group"
                >
                  <td className="py-3 pr-4">
                    <span className="font-bold text-white group-hover:text-secondary transition-colors">
                      {row.player_name}
                    </span>
                  </td>
                  <td className="py-3 text-right text-slate-400 font-medium">{row.overs}</td>
                  <td className="py-3 text-right font-bold">{row.runs}</td>
                  <td className="py-3 text-right">
                    <span className={`font-black text-base ${row.wickets >= 3 ? "text-accent" : row.wickets >= 1 ? "text-primary" : "text-slate-400"}`}>
                      {row.wickets}
                    </span>
                  </td>
                  <td className="py-3 text-right text-slate-500 font-medium">{row.wides}</td>
                  <td className="py-3 text-right text-slate-500 font-medium">{row.no_balls}</td>
                  <td className={`py-3 text-right font-black text-sm ${getEcoColor(row.economy)}`}>
                    {row.economy.toFixed(2)}
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ScorecardTable;