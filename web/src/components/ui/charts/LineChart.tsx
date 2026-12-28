"use client";

import { useMemo, useState } from "react";
import { ChartDataTable } from "./ChartDataTable";
import { seriesColor } from "./palette";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

export type LineSeries = { label: string; points: { x: string; y: number }[] };

const WIDTH = 760;
const HEIGHT = 220;
const PAD_LEFT = 80;
const PAD = 24;
const MAX_VISIBLE_BY_DEFAULT = 6;

/** Multi-series line chart - legend, axis labels, hover value, a
 * screen-reader data table fallback. Used for A1's 36-month stock
 * value and A3's monthly issues by family.
 *
 * When there are more series than fit cleanly on one chart, only the
 * top ones by total volume are shown by default; the rest are in the
 * legend, dimmed, and a click brings any of them back. */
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

  const seriesKey = series.map((s) => s.label).join("|");
  const defaultHidden = useMemo(() => {
    if (series.length <= MAX_VISIBLE_BY_DEFAULT) return new Set<string>();
    const totals = series.map((s) => ({ label: s.label, total: s.points.reduce((sum, p) => sum + p.y, 0) }));
    totals.sort((a, b) => b.total - a.total);
    return new Set(totals.slice(MAX_VISIBLE_BY_DEFAULT).map((t) => t.label));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seriesKey]);

  const [hidden, setHidden] = useState(defaultHidden);
  const visibleSeries = series.filter((s) => !hidden.has(s.label));

  function toggleSeries(label: string) {
    setHidden((prev) => {
      const next = new Set(prev);
      if (next.has(label)) next.delete(label);
      else next.add(label);
      return next;
    });
  }

  const pointCount = Math.max(...series.map((s) => s.points.length), 1);
  const values = visibleSeries.flatMap((s) => s.points.map((p) => p.y));
  const min = values.length ? Math.min(0, Math.floor(Math.min(...values))) : 0;
  const max = values.length ? Math.ceil(Math.max(...values) * 1.05) || 1 : 1;

  const xFor = (i: number) => PAD_LEFT + (i / Math.max(pointCount - 1, 1)) * (WIDTH - PAD_LEFT - PAD);
  const yFor = (v: number) => HEIGHT - PAD - ((v - min) / (max - min || 1)) * (HEIGHT - PAD * 2);

  const xLabels = series[0]?.points.map((p) => p.x) ?? [];
  const xTickIndices = pointCount > 1 ? [...new Set([0, Math.round((pointCount - 1) / 2), pointCount - 1])] : [0];
  const yTicks = [min, (min + max) / 2, max];

  if (series.flatMap((s) => s.points).length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }

  return (
    <div>
      <div className="flex items-center gap-3 mb-2 flex-wrap">
        {series.map((s, i) => {
          const isHidden = hidden.has(s.label);
          return (
            <button
              key={s.label}
              type="button"
              onClick={() => toggleSeries(s.label)}
              className={`flex items-center gap-1 ts-small ${isHidden ? "text-muted opacity-50" : "text-muted"} hover:opacity-100`}
              aria-pressed={!isHidden}
              title={isHidden ? `Show ${s.label}` : `Hide ${s.label}`}
            >
              <span
                className="w-2 h-2 rounded-full inline-block"
                style={{ backgroundColor: isHidden ? "var(--color-line-strong)" : seriesColor(i) }}
              />
              {s.label}
            </button>
          );
        })}
      </div>
      {series.length > MAX_VISIBLE_BY_DEFAULT ? (
        <p className="ts-small text-muted mb-2">Showing top {visibleSeries.length} of {series.length} by volume - click a name above to show or hide it.</p>
      ) : null}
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
          {visibleSeries.map((s) => {
            const i = series.indexOf(s);
            return (
              <polyline
                key={s.label}
                points={s.points.map((p, j) => `${xFor(j)},${yFor(p.y)}`).join(" ")}
                fill="none"
                stroke={seriesColor(i)}
                strokeWidth={2}
              />
            );
          })}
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
            {visibleSeries.map((s) => {
              const i = series.indexOf(s);
              return (
                <div key={s.label} className="flex items-center gap-1.5 text-muted">
                  <span className="w-1.5 h-1.5 rounded-full inline-block" style={{ backgroundColor: seriesColor(i) }} />
                  {s.label}: {s.points[hoverIndex] ? formatY(s.points[hoverIndex].y) : "-"}
                </div>
              );
            })}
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
