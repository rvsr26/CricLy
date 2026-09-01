import React from "react";

interface FOW {
  wicket_number: number;
  score_at_fall: number;
  over_ball: number;
  player_name: string;
  wicket_type?: string;
  bowler_name?: string;
}

interface Props {
  data: FOW[];
  title?: string;
}

const FallOfWickets: React.FC<Props> = ({ data, title = "Fall of Wickets" }) => {
  if (!data || data.length === 0) {
    return (
      <div className="text-center py-6 text-slate-500 text-xs font-medium">
        No wickets yet
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h4 className="text-[11px] font-black text-slate-500 uppercase tracking-[0.3em]">{title}</h4>
      <div className="flex flex-wrap gap-2">
        {data.map((fow, i) => (
          <div
            key={i}
            className="group flex items-center gap-2 px-3 py-2 bg-white/[0.03] border border-white/5 rounded-xl hover:border-accent/30 transition-colors cursor-default"
            title={`${fow.player_name} - ${fow.wicket_type || "out"} b. ${fow.bowler_name || "?"} at ${fow.over_ball} overs`}
          >
            <div className="w-5 h-5 rounded-full bg-accent/20 flex items-center justify-center text-[9px] font-black text-accent">
              {fow.wicket_number}
            </div>
            <div>
              <div className="text-xs font-bold text-white">{fow.score_at_fall}</div>
              <div className="text-[9px] text-slate-500 font-medium">{fow.over_ball} ov</div>
            </div>
            <div className="hidden group-hover:block absolute mt-12 z-10 bg-surface border border-white/10 rounded-lg p-3 text-xs shadow-xl min-w-40">
              <div className="font-bold text-white">{fow.player_name}</div>
              <div className="text-slate-400 capitalize">{fow.wicket_type}</div>
              {fow.bowler_name && <div className="text-slate-500">b. {fow.bowler_name}</div>}
            </div>
          </div>
        ))}
      </div>

      {/* Timeline line */}
      <div className="relative">
        <div className="absolute top-3 left-0 right-0 h-0.5 bg-white/5" />
        <div className="flex gap-1 overflow-x-auto pb-2">
          {data.map((fow, i) => (
            <div key={i} className="flex flex-col items-center gap-1 shrink-0 min-w-14">
              <div className="w-6 h-6 rounded-full bg-accent/20 border-2 border-accent flex items-center justify-center z-10 text-[9px] font-black text-accent">
                {fow.wicket_number}
              </div>
              <div className="text-[9px] font-black text-white">{fow.score_at_fall}</div>
              <div className="text-[8px] text-slate-600">{fow.over_ball}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default FallOfWickets;