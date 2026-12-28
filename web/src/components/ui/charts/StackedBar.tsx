"use client";

import { useState } from "react";
import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const WIDTH = 760;
const HEIGHT = 220;
const PAD_LEFT = 80;
const PAD = 24;
const LEGEND_H = 24;

/** Stacked bar chart, one bar per group split into named segments -
 * used for A1's stock value by depot x criticality and A6's approved/
 * changed/rejected per week. */
export function StackedBar({
  data,
  segmentKeys,
  segmentColors,
  title,
  valueFormat = "plain",
}: {
  data: { label: string; segments: Record<string, number> }[];
  segmentKeys: string[];
  segmentColors: Record<string, string>;
  title: string;
  valueFormat?: ValueFormat;
}) {
  const formatValue = resolveValueFormat(valueFormat);
  const [hover, setHover] = useState<{ barIndex: number; segKey: string } | null>(null);
  if (data.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }
  const totals = data.map((d) => segmentKeys.reduce((sum, k) => sum + (d.segments[k] ?? 0), 0));
  const max = Math.max(...totals, 1) * 1.05;
  const yTicks = [0, max / 2, max];
  // U4: a bar is centred in its slot and never wider than 40px, so a
  // handful of bars (or just one) never stretches edge to edge.
  const groupWidth = (WIDTH - PAD_LEFT - PAD) / data.length;
  const barWidth = Math.min(groupWidth * 0.7, 40);
  const chartHeight = HEIGHT - LEGEND_H;
  const yFor = (v: number) => chartHeight - PAD - (v / max) * (chartHeight - PAD * 2);

  return (
    <div>
      <div className="flex items-center gap-4 mb-2 flex-wrap">
        {segmentKeys.map((k) => (
          <span key={k} className="flex items-center gap-1 ts-small text-muted">
            <span className="w-2 h-2 rounded-full inline-block" style={{ backgroundColor: segmentColors[k] }} />
            {k}
          </span>
        ))}
      </div>
      <div role="img" aria-label={title} className="relative">
        <svg width="100%" viewBox={`0 0 ${WIDTH} ${chartHeight}`} aria-hidden="true">
          {yTicks.map((v) => (
            <g key={v}>
              <text x={PAD_LEFT - 8} y={yFor(v) + 4} textAnchor="end" fontSize={11} fill="var(--color-muted)">
                {formatValue(v)}
              </text>
              <line x1={PAD_LEFT} x2={WIDTH - PAD} y1={yFor(v)} y2={yFor(v)} stroke="var(--color-line)" strokeDasharray={v === 0 ? undefined : "2,3"} />
            </g>
          ))}
          {data.map((d, i) => {
            const x = PAD_LEFT + i * groupWidth + (groupWidth - barWidth) / 2;
            const w = barWidth;
            let cumulative = 0;
            return (
              <g key={d.label}>
                {segmentKeys.map((k) => {
                  const v = d.segments[k] ?? 0;
                  const yTop = yFor(cumulative + v);
                  const yBottom = yFor(cumulative);
                  cumulative += v;
                  const isHovered = hover?.barIndex === i && hover?.segKey === k;
                  return (
                    <rect
                      key={k}
                      x={x}
                      y={yTop}
                      width={w}
                      height={Math.max(0, yBottom - yTop)}
                      fill={segmentColors[k]}
                      opacity={hover && !isHovered ? 0.6 : 1}
                      tabIndex={0}
                      role="img"
                      aria-label={`${d.label}, ${k}: ${formatValue(v)}`}
                      onMouseEnter={() => setHover({ barIndex: i, segKey: k })}
                      onMouseLeave={() => setHover(null)}
                      onFocus={() => setHover({ barIndex: i, segKey: k })}
                      onBlur={() => setHover(null)}
                      style={{ outline: "none" }}
                    />
                  );
                })}
                <text x={x + w / 2} y={chartHeight - 4} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
                  {d.label}
                </text>
              </g>
            );
          })}
        </svg>
        {hover ? (
          <div
            className="absolute top-0 card px-2 py-1.5 ts-small pointer-events-none"
            style={{ left: `${((PAD_LEFT + hover.barIndex * groupWidth + groupWidth / 2) / WIDTH) * 100}%`, transform: "translateX(-50%)" }}
          >
            <div className="font-semibold text-ink">
              {data[hover.barIndex].label} · {hover.segKey}
            </div>
            <div className="text-muted">
              {formatValue(data[hover.barIndex].segments[hover.segKey] ?? 0)} of {formatValue(totals[hover.barIndex])} total
            </div>
          </div>
        ) : null}
      </div>
      <ChartDataTable
        caption={title}
        columns={["Label", ...segmentKeys]}
        rows={data.map((d) => [d.label, ...segmentKeys.map((k) => formatValue(d.segments[k] ?? 0))])}
      />
    </div>
  );
}
