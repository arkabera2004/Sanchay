import Link from "next/link";
import { depotName } from "@/lib/format";
import type { AccuracyOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { StatCard } from "@/components/ui/StatCard";
import { AccuracyBar } from "@/components/ui/AccuracyBar";
import { WeeksFilter } from "@/components/sanchay/WeeksFilter";

const WIDTH = 760;
const HEIGHT = 200;
const PAD = 28;

const MODEL_BY_PATTERN: Record<string, string> = {
  Steady: "Exponential smoothing",
  Seasonal: "Seasonal with fleet and schedule",
  Lumpy: "Croston and TSB",
  New: "Borrowed from a similar item",
};

function AccuracySeriesChart({ series }: { series: AccuracyOut["series"] }) {
  if (series.length === 0) return null;
  const values = series.flatMap((p) => [p.sanchay_accuracy_pct, p.aac_accuracy_pct]);
  const min = Math.floor((Math.min(...values) - 5) / 10) * 10;
  const max = Math.ceil((Math.max(...values) + 5) / 10) * 10;
  const xFor = (i: number) => PAD + 24 + (i / Math.max(series.length - 1, 1)) * (WIDTH - PAD * 2 - 24);
  const yFor = (v: number) => HEIGHT - PAD - ((v - min) / (max - min)) * (HEIGHT - PAD * 2);

  const sanchayPts = series.map((p, i) => `${xFor(i)},${yFor(p.sanchay_accuracy_pct)}`).join(" ");
  const aacPts = series.map((p, i) => `${xFor(i)},${yFor(p.aac_accuracy_pct)}`).join(" ");

  const yTicks = [min, min + (max - min) / 2, max];
  const xTickIndices = [...new Set([0, Math.round((series.length - 1) / 3), Math.round(((series.length - 1) * 2) / 3), series.length - 1])];

  return (
    <svg width="100%" viewBox={`0 0 ${WIDTH} ${HEIGHT + 20}`}>
      {yTicks.map((v) => (
        <text key={v} x={PAD + 20} y={yFor(v) + 4} textAnchor="end" fontSize={11} fill="var(--color-muted)">
          {v.toFixed(0)}%
        </text>
      ))}
      <polyline points={sanchayPts} fill="none" stroke="var(--color-action)" strokeWidth={2} />
      <polyline points={aacPts} fill="none" stroke="var(--color-muted)" strokeWidth={2} />
      <line x1={PAD + 24} x2={WIDTH - PAD} y1={HEIGHT - PAD} y2={HEIGHT - PAD} stroke="var(--color-line)" />
      {xTickIndices.map((i) => (
        <text key={i} x={xFor(i)} y={HEIGHT - PAD + 16} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
          W{i + 1}
        </text>
      ))}
    </svg>
  );
}

export function Accuracy({ data }: { data: AccuracyOut }) {
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Forecast accuracy</h1>
          <p className="text-body mt-1">How close the forecasts were to real issues, measured against the AAC method on the same items.</p>
        </div>
        <WeeksFilter weeks={data.weeks} />
      </div>

      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="Sanchay accuracy"
          value={`${data.sanchay_accuracy_pct.toFixed(0)}%`}
          subtext={`${(data.sanchay_accuracy_pct - data.aac_accuracy_pct).toFixed(0)} points above the AAC method`}
          tone="pass"
        />
        <StatCard label="AAC method" value={`${data.aac_accuracy_pct.toFixed(0)}%`} subtext="Same items, same weeks" />
        <StatCard
          label="Bias"
          value={`${data.bias_pct > 0 ? "+" : ""}${data.bias_pct.toFixed(0)}%`}
          subtext={data.bias_pct > 0 ? "Slightly over forecasting" : data.bias_pct < 0 ? "Slightly under forecasting" : "No bias"}
        />
        <StatCard label="Low confidence items" value={String(data.low_confidence_count)} subtext="Shown to the officer, not hidden" />
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <div className="flex items-center gap-4 mb-3">
            <h2 className="ts-section font-semibold">Accuracy by week</h2>
            <span className="flex items-center gap-1 ts-small text-action">
              <span className="w-2 h-2 rounded-full bg-action inline-block" /> Sanchay
            </span>
            <span className="flex items-center gap-1 ts-small text-muted">
              <span className="w-2 h-2 rounded-full bg-muted inline-block" /> AAC method
            </span>
          </div>
          <AccuracySeriesChart series={data.series} />
        </div>

        <div className="card p-5">
          <h2 className="ts-section font-semibold mb-3">Largest misses</h2>
          <div className="flex flex-col divide-y divide-line">
            {data.largest_misses.map((m, i) => (
              <div key={i} className="py-2 flex items-center justify-between gap-2">
                <div>
                  <div className="font-medium">{m.description}</div>
                  <div className="text-muted ts-small">
                    {depotName(m.depot_code)} · Forecast {m.forecast.toFixed(0)}, actual {m.actual.toFixed(0)}
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <Chip tone={m.actual > m.forecast ? "fail" : "amber"}>
                    {m.actual > m.forecast ? "-" : "+"}
                    {m.abs_error_pct.toFixed(0)}%
                  </Chip>
                  <Link href={`/items/${encodeURIComponent(m.pl_number)}/${m.depot_code}`} className="text-action ts-small">
                    Open
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h2 className="ts-section font-semibold mb-3">By demand pattern</h2>
        <table className="w-full ts-body">
          <thead>
            <tr className="ts-table-header text-muted text-left">
              <th className="py-2 px-2 font-semibold">Pattern</th>
              <th className="py-2 px-2 font-semibold text-right">Items</th>
              <th className="py-2 px-2 font-semibold">Model used</th>
              <th className="py-2 px-2 font-semibold text-right">Sanchay accuracy</th>
              <th className="py-2 px-2 font-semibold text-right">AAC method</th>
              <th className="py-2 px-2 font-semibold text-right">Difference</th>
            </tr>
          </thead>
          <tbody>
            {data.by_pattern.map((p) => (
              <tr key={p.pattern} className="border-t border-line">
                <td className="py-2.5 px-2">
                  <Chip>{p.pattern}</Chip>
                </td>
                <td className="py-2.5 px-2 text-right">{p.pairs_scored.toLocaleString("en-IN")}</td>
                <td className="py-2.5 px-2 text-muted">{MODEL_BY_PATTERN[p.pattern] ?? "-"}</td>
                <td className="py-2.5 px-2">
                  <div className="flex justify-end">
                    <AccuracyBar pct={p.accuracy_pct} />
                  </div>
                </td>
                <td className="py-2.5 px-2 text-right">{p.pattern === "New" ? "No AAC yet" : `${p.aac_accuracy_pct.toFixed(0)}%`}</td>
                <td
                  className={`py-2.5 px-2 text-right ${
                    p.pattern === "New"
                      ? "text-muted"
                      : Math.round(p.accuracy_pct - p.aac_accuracy_pct) > 0
                        ? "text-pass"
                        : Math.round(p.accuracy_pct - p.aac_accuracy_pct) < 0
                          ? "text-fail"
                          : "text-muted"
                  }`}
                >
                  {p.pattern === "New"
                    ? "Nothing to compare"
                    : Math.round(p.accuracy_pct - p.aac_accuracy_pct) === 0
                      ? "+0"
                      : `${Math.round(p.accuracy_pct - p.aac_accuracy_pct) > 0 ? "+" : "-"}${Math.abs(Math.round(p.accuracy_pct - p.aac_accuracy_pct))}`}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
