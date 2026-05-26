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
