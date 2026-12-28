"use client";

import { useState } from "react";
import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const WIDTH = 760;
const HEIGHT = 200;
const PAD_LEFT = 80;
const PAD = 24;

/** Single-series bar chart with axis labels and a hover tooltip showing
 * the exact value - used for A3's issues per 100 wagons by depot and
 * A5's value due by month. */
export function BarChart({
  data,
  title,
  valueFormat = "plain",
}: {
  data: { label: string; value: number }[];
  title: string;
  valueFormat?: ValueFormat;
}) {
  const formatValue = resolveValueFormat(valueFormat);
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);
  if (data.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }
  const max = Math.max(...data.map((d) => d.value), 1) * 1.05;
  const yTicks = [0, max / 2, max];
  // U4: a bar is centred in its slot and never wider than 40px, so it
  // never stretches edge to edge even with very few bars.
  const groupWidth = (WIDTH - PAD_LEFT - PAD) / data.length;
  const barWidth = Math.min(groupWidth * 0.7, 40);
  const yFor = (v: number) => HEIGHT - PAD - (v / max) * (HEIGHT - PAD * 2);
  // U3: with <=12 bars, print the value above each one permanently.
  const showValueLabels = data.length <= 12;

  return (
    <div>
      <div role="img" aria-label={title} className="relative">
        <svg width="100%" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} aria-hidden="true" onMouseLeave={() => setHoverIndex(null)}>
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
            const y = yFor(d.value);
            return (
              <g
                key={d.label}
                onMouseEnter={() => setHoverIndex(i)}
                onFocus={() => setHoverIndex(i)}
                onBlur={() => setHoverIndex(null)}
                tabIndex={0}
                role="img"
                aria-label={`${d.label}: ${formatValue(d.value)}`}
                style={{ outline: "none" }}
              >
                <rect x={PAD_LEFT + i * groupWidth} y={0} width={groupWidth} height={HEIGHT - PAD} fill="transparent" />
                <rect x={x} y={y} width={w} height={HEIGHT - PAD - y} fill="var(--color-action)" rx={2} opacity={hoverIndex === null || hoverIndex === i ? 1 : 0.5} />
                {showValueLabels ? (
                  <text x={x + w / 2} y={y - 6} textAnchor="middle" fontSize={11} fontWeight={600} fill="var(--color-ink)">
                    {formatValue(d.value)}
                  </text>
                ) : null}
                <text x={x + w / 2} y={HEIGHT - 4} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
                  {d.label}
                </text>
              </g>
            );
          })}
        </svg>
        {hoverIndex !== null ? (
          <div
            className="absolute top-0 card px-2 py-1.5 ts-small pointer-events-none font-semibold text-ink"
            style={{ left: `${((PAD_LEFT + hoverIndex * groupWidth + groupWidth / 2) / WIDTH) * 100}%`, transform: "translateX(-50%)" }}
          >
            {data[hoverIndex].label}: {formatValue(data[hoverIndex].value)}
          </div>
        ) : null}
      </div>
      <ChartDataTable caption={title} columns={["Label", "Value"]} rows={data.map((d) => [d.label, formatValue(d.value)])} />
    </div>
  );
}
