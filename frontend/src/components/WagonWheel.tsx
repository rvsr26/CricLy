import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';

interface Ball {
  wagon_x: number;
  wagon_y: number;
  runs: number;
}

const WagonWheel = ({ data }: { data: Ball[] }) => {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current || !data) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const width = 300;
    const height = 300;
    const radius = Math.min(width, height) / 2 - 20;

    const g = svg.append("g")
      .attr("transform", `translate(${width / 2},${height / 2})`);

    // Draw field boundary
    g.append("circle")
      .attr("r", radius)
      .attr("fill", "none")
      .attr("stroke", "rgba(255,255,255,0.1)")
      .attr("stroke-width", 2);

    // Draw pitch
    g.append("rect")
      .attr("x", -10)
      .attr("y", -30)
      .attr("width", 20)
      .attr("height", 60)
      .attr("fill", "rgba(255,255,255,0.05)")
      .attr("stroke", "rgba(255,255,255,0.1)");

    // Draw shots
    data.forEach((ball) => {
      const color = ball.runs === 4 ? "#0ea5e9" : ball.runs === 6 ? "#f43f5e" : "#6366f1";
      const opacity = ball.runs === 0 ? 0.2 : 0.8;

      g.append("line")
        .attr("x1", 0)
        .attr("y1", 0)
        .attr("x2", (ball.wagon_x - 50) * radius / 50)
        .attr("y2", (ball.wagon_y - 50) * radius / 50)
        .attr("stroke", color)
        .attr("stroke-width", ball.runs > 0 ? 2 : 1)
        .attr("stroke-opacity", opacity)
        .attr("stroke-linecap", "round");

      if (ball.runs > 0) {
        g.append("circle")
          .attr("cx", (ball.wagon_x - 50) * radius / 50)
          .attr("cy", (ball.wagon_y - 50) * radius / 50)
          .attr("r", ball.runs === 6 ? 4 : 2)
          .attr("fill", color);
      }
    });

  }, [data]);

  return (
    <div className="flex flex-col items-center gap-4">
      <svg ref={svgRef} width="300" height="300" className="overflow-visible" />
      <div className="flex gap-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">
        <div className="flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-accent" /> 6 Runs</div>
        <div className="flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-primary" /> 4 Runs</div>
        <div className="flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-secondary" /> Others</div>
      </div>
    </div>
  );
};

export default WagonWheel;
