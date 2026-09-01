/* eslint-disable */
﻿import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { MessageSquare,  Zap, ChevronDown, ChevronUp } from "lucide-react";

interface CommentaryEntry {
  text: string;
  over_ball?: number;
  is_ai_generated?: boolean;
  commentary_type?: string;
}

interface BallDesc_removed {
  over_ball: number;
  description: string;
  runs: number;
  is_wicket: boolean;
  event_type: string;
  innings?: number;
}

interface Props {
  commentary?: CommentaryEntry[];
  overSummary?: any[];
  currentCommentary?: string;
}

type FilterType = "all" | "wickets" | "boundaries" | "ai";

const getBallColor = (desc: string, isWicket: boolean, eventType: string) => {
  if (isWicket || desc === "W") return "bg-accent/20 border-accent text-accent";
  if (desc === "6" || desc === "4") return "bg-primary/20 border-primary text-primary";
  if (eventType === "wide" || eventType === "no_ball") return "bg-yellow-500/20 border-yellow-500 text-yellow-400";
  return "bg-white/5 border-white/10 text-slate-300";
};

const CommentaryFeed: React.FC<Props> = ({ commentary = [], overSummary = [], currentCommentary }) => {
  const [filter, setFilter] = useState<FilterType>("all");
  const [expandedOver, setExpandedOver] = useState<number | null>(null);

  const filters: { label: string; value: FilterType }[] = [
    { label: "All", value: "all" },
    { label: "Wickets", value: "wickets" },
    { label: "Boundaries", value: "boundaries" },
    { label: "AI", value: "ai" },
  ];

  const filteredCommentary = commentary.filter((c) => {
    if (filter === "ai") return c.is_ai_generated;
    if (filter === "wickets") return c.text.toLowerCase().includes("wicket") || c.text.includes(" W ");
    if (filter === "boundaries") return c.text.includes(" FOUR") || c.text.includes(" SIX") || c.text.includes("boundary");
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Filter Chips */}
      <div className="flex gap-2 flex-wrap">
        {filters.map((f) => (
          <button
            key={f.value}
            onClick={() => setFilter(f.value)}
            className={`px-3 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest transition-all ${
              filter === f.value
                ? "bg-primary text-white shadow-lg shadow-primary/30"
                : "bg-white/5 text-slate-400 hover:bg-white/10"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Over-by-over Breakdown */}
      {overSummary.length > 0 && (
        <div className="space-y-3">
          <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em]">Over Breakdown</h4>
          {[...overSummary].reverse().map((over: any, i: number) => (
            <div key={i} className="glass-panel p-4 border-white/5">
              <button
                onClick={() => setExpandedOver(expandedOver === i ? null : i)}
                className="w-full flex items-center justify-between"
              >
                <div className="flex items-center gap-4">
                  <span className="text-[10px] font-black text-slate-500 uppercase">Over {over.over_number}</span>
                  <span className="text-xs font-bold text-slate-400">{over.bowler_name}</span>
                  <span className="text-xs font-black text-primary">
                    {over.runs} runs
                    {over.wickets > 0 && (
                      <span className="text-accent ml-2">{over.wickets}W</span>
                    )}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex gap-1">
                    {over.balls.map((ball: any, j: number) => (
                      <div
                        key={j}
                        className={`w-8 h-8 rounded-xl flex items-center justify-center text-[10px] font-black border ${getBallColor(ball.desc, ball.is_wicket, ball.event_type)}`}
                      >
                        {ball.desc}
                      </div>
                    ))}
                  </div>
                  {expandedOver === i ? <ChevronUp size={14} className="text-slate-500" /> : <ChevronDown size={14} className="text-slate-500" />}
                </div>
              </button>
            </div>
          ))}
        </div>
      )}

      {/* AI Commentary */}
      {currentCommentary && (
        <div className="flex items-start gap-4 p-5 rounded-2xl bg-primary/5 border border-primary/20">
          <div className="p-3 bg-primary rounded-xl shadow-lg shadow-primary/20 shrink-0">
            <MessageSquare size={18} className="text-white" />
          </div>
          <div>
            <div className="text-[9px] font-black text-primary uppercase tracking-[0.4em] mb-2 flex items-center gap-1">
              <Zap size={10} className="fill-primary" /> AI Live Commentary
            </div>
            <p className="text-sm font-medium italic leading-relaxed text-slate-200">
              {currentCommentary}
            </p>
          </div>
        </div>
      )}

      {/* Commentary List */}
      <div className="space-y-3">
        <AnimatePresence>
          {filteredCommentary.length === 0 ? (
            <div className="text-center py-8 text-slate-500 text-sm font-medium">
              No commentary available
            </div>
          ) : (
            filteredCommentary.slice(0, 50).map((entry, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.02 }}
                className={`flex items-start gap-4 p-4 rounded-xl border transition-colors ${
                  entry.is_ai_generated
                    ? "bg-primary/5 border-primary/20"
                    : "bg-white/[0.02] border-white/5 hover:border-white/10"
                }`}
              >
                <div className="shrink-0">
                  {entry.over_ball !== undefined && (
                    <div className="text-[10px] font-black text-slate-500 w-10 text-center">
                      {entry.over_ball}
                    </div>
                  )}
                </div>
                <p className="text-sm text-slate-300 leading-relaxed font-medium flex-1">
                  {entry.text}
                </p>
                {entry.is_ai_generated && (
                  <span className="text-[8px] px-1.5 py-0.5 bg-primary/20 text-primary rounded font-black uppercase tracking-wider shrink-0">
                    AI
                  </span>
                )}
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default CommentaryFeed;