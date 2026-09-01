import React from "react";

interface PitchPoint {
  x: number;
  y: number;
  runs: number;
  is_wicket: boolean;
  shot_type?: string;
}

interface Props {
  data: PitchPoint[];
}

const PITCH_WIDTH = 200;
const PITCH_HEIGHT = 320;

const getPointColor = (runs: number, isWicket: boolean) => {
  if (isWicket) return "#f43f5e";
  if (runs === 6) return "#22c55e";
  if (runs === 4) return "#0ea5e9";
  if (runs > 0) return "#f59e0b";
  return "#64748b";
};

const PitchMap: React.FC<Props> = ({ data }) => {
  if (!data || data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-48 text-slate-500 text-sm gap-2">
        <div className="w-12 h-12 border-2 border-dashed border-white/10 rounded-full flex items-center justify-center">
          <span className="text-lg">🏏</span>
        </div>
        <span className="font-medium text-xs">No pitch map data available</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center gap-4">
      <div className="relative">
        <svg width={PITCH_WIDTH} height={PITCH_HEIGHT} viewBox={`0 0 ${PITCH_WIDTH} ${PITCH_HEIGHT}`}>
          {/* Pitch outline */}
          <rect x="60" y="10" width="80" height="300" rx="4" fill="rgba(255,255,255,0.03)" stroke="rgba(255,255,255,0.1)" strokeWidth="1" />
          
          {/* Crease lines */}
          <line x1="60" y1="50" x2="140" y2="50" stroke="rgba(255,255,255,0.15)" strokeWidth="1.5" />
          <line x1="60" y1="260" x2="140" y2="260" stroke="rgba(255,255,255,0.15)" strokeWidth="1.5" />
          
          {/* Zone labels */}
          <text x="100" y="32" textAnchor="middle" fill="rgba(255,255,255,0.2)" fontSize="8" fontFamily="monospace">SHORT</text>
          <text x="100" y="155" textAnchor="middle" fill="rgba(255,255,255,0.2)" fontSize="8" fontFamily="monospace">GOOD LENGTH</text>
          <text x="100" y="280" textAnchor="middle" fill="rgba(255,255,255,0.2)" fontSize="8" fontFamily="monospace">FULL</text>

          {/* Zone dividers */}
          <line x1="60" y1="100" x2="140" y2="100" stroke="rgba(255,255,255,0.06)" strokeWidth="1" strokeDasharray="3,3" />
          <line x1="60" y1="200" x2="140" y2="200" stroke="rgba(255,255,255,0.06)" strokeWidth="1" strokeDasharray="3,3" />

          {/* Stumps */}
          {[90, 100, 110].map((x) => (
            <React.Fragment key={x}>
              <line x1={x} y1="255" x2={x} y2="270" stroke="rgba(255,255,255,0.4)" strokeWidth="1.5" />
              <line x1={x} y1="45" x2={x} y2="55" stroke="rgba(255,255,255,0.4)" strokeWidth="1.5" />
            </React.Fragment>
          ))}

          {/* Data points */}
          {data.map((point, i) => {
            const px = 60 + (point.x / 100) * 80;
            const py = 10 + (point.y / 100) * 300;
            const color = getPointColor(point.runs, point.is_wicket);
            return (
              <g key={i}>
                <circle cx={px} cy={py} r={point.is_wicket ? 5 : 4} fill={color} opacity={0.75} />
                {point.is_wicket && (
                  <circle cx={px} cy={py} r={7} fill="none" stroke={color} opacity={0.4} strokeWidth={1} />
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-3 justify-center">
        {[
          { color: "#22c55e", label: "Six" },
          { color: "#0ea5e9", label: "Four" },
          { color: "#f59e0b", label: "1-3 runs" },
          { color: "#64748b", label: "Dot" },
          { color: "#f43f5e", label: "Wicket" },
        ].map((item) => (
          <div key={item.label} className="flex items-center gap-1">
            <div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }} />
            <span className="text-[9px] text-slate-500 font-bold uppercase">{item.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PitchMap;