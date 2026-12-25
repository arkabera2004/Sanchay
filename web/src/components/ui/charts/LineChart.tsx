"use client";

import { useState } from "react";
import { ChartDataTable } from "./ChartDataTable";
import { seriesColor } from "./palette";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

export type LineSeries = { label: string; points: { x: string; y: number }[] };

const WIDTH = 760;
const HEIGHT = 220;
const PAD_LEFT = 80;
const PAD = 24;

/** Multi-series line chart - legend, axis labels, hover value, a
 * screen-reader data table fallback. Used for A1's 36-month stock
 * value and A3's monthly issues by family. */
export function LineChart({
  series,
  title,
  valueFormat = "plain",
}: {
  series: LineSeries[];
  title: string;
  valueFormat?: ValueFormat;
}) {
  const formatY = resolveValueFormat(valueFormat);
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);
  const pointCount = Math.max(...series.map((s) => s.points.length), 1);
  const values = series.flatMap((s) => s.points.map((p) => p.y));
  const min = values.length ? Math.min(0, Math.floor(Math.min(...values))) : 0;
  const max = values.length ? Math.ceil(Math.max(...values) * 1.05) || 1 : 1;

  const xFor = (i: number) => PAD_LEFT + (i / Math.max(pointCount - 1, 1)) * (WIDTH - PAD_LEFT - PAD);
  const yFor = (v: number) => HEIGHT - PAD - ((v - min) / (max - min || 1)) * (HEIGHT - PAD * 2);

  const xLabels = series[0]?.points.map((p) => p.x) ?? [];
  const xTickIndices = pointCount > 1 ? [...new Set([0, Math.round((pointCount - 1) / 2), pointCount - 1])] : [0];
  const yTicks = [min, (min + max) / 2, max];

  if (values.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }

  return (
    <div>
      <div className="flex items-center gap-4 mb-2 flex-wrap">
        {series.map((s, i) => (
          <span key={s.label} className="flex items-center gap-1 ts-small text-muted">
            <span className="w-2 h-2 rounded-full inline-block" style={{ backgroundColor: seriesColor(i) }} />
            {s.label}
          </span>
        ))}
      </div>
      <div role="img" aria-label={title} className="relative">
        <svg
          width="100%"
          viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
          aria-hidden="true"
          onMouseMove={(e) => {
            const rect = e.currentTarget.getBoundingClientRect();
            const relX = ((e.clientX - rect.left) / rect.width) * WIDTH;
            const idx = Math.round(((relX - PAD_LEFT) / (WIDTH - PAD_LEFT - PAD)) * (pointCount - 1));
            setHoverIndex(Math.min(Math.max(idx, 0), pointCount - 1));
          }}
          onMouseLeave={() => setHoverIndex(null)}
        >
          {yTicks.map((v) => (
            <g key={v}>
              <text x={PAD_LEFT - 8} y={yFor(v) + 4} textAnchor="end" fontSize={11} fill="var(--color-muted)">
                {formatY(v)}
              </text>
              <line x1={PAD_LEFT} x2={WIDTH - PAD} y1={yFor(v)} y2={yFor(v)} stroke="var(--color-line)" strokeDasharray={v === min ? undefined : "2,3"} />
            </g>
          ))}
          {series.map((s, i) => (
            <polyline
              key={s.label}
              points={s.points.map((p, j) => `${xFor(j)},${yFor(p.y)}`).join(" ")}
              fill="none"
              stroke={seriesColor(i)}
              strokeWidth={2}
            />
          ))}
          {xTickIndices.map((i) => (
            <text key={i} x={xFor(i)} y={HEIGHT - 4} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
              {xLabels[i]}
            </text>
          ))}
          {hoverIndex !== null ? <line x1={xFor(hoverIndex)} x2={xFor(hoverIndex)} y1={0} y2={HEIGHT - PAD} stroke="var(--color-line-strong)" /> : null}
        </svg>
        {hoverIndex !== null ? (
          <div
            className="absolute top-0 card px-2 py-1.5 ts-small pointer-events-none"
            style={{ left: `${(xFor(hoverIndex) / WIDTH) * 100}%`, transform: "translateX(-50%)" }}
          >
            <div className="font-semibold text-ink">{xLabels[hoverIndex]}</div>
            {series.map((s, i) => (
              <div key={s.label} className="flex items-center gap-1.5 text-muted">
                <span className="w-1.5 h-1.5 rounded-full inline-block" style={{ backgroundColor: seriesColor(i) }} />
                {s.label}: {s.points[hoverIndex] ? formatY(s.points[hoverIndex].y) : "-"}
              </div>
            ))}
          </div>
        ) : null}
      </div>
      <ChartDataTable
        caption={title}
        columns={["Period", ...series.map((s) => s.label)]}
        rows={xLabels.map((x, i) => [x, ...series.map((s) => (s.points[i] ? formatY(s.points[i].y) : "-"))])}
      />
    </div>
  );
}
