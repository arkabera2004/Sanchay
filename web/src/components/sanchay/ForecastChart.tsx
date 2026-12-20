import type { SeriesPoint } from "@/lib/api";

const WIDTH = 760;
const HEIGHT = 220;
const PAD = 28;

export function ForecastChart({
  history,
  forecast,
  similarHistory,
  aacMonthly,
}: {
  history: SeriesPoint[];
  forecast: SeriesPoint[];
  similarHistory?: SeriesPoint[] | null;
  aacMonthly?: number | null;
}) {
  const months = [...history.map((h) => h.month), ...forecast.map((f) => f.month)];
  const n = months.length;
  if (n === 0) return null;

  const values: number[] = [];
  history.forEach((h) => h.actual != null && values.push(h.actual));
  forecast.forEach((f) => {
    if (f.q90 != null) values.push(f.q90);
    if (f.forecast != null) values.push(f.forecast);
  });
  similarHistory?.forEach((h) => h.actual != null && values.push(h.actual));
  if (aacMonthly) values.push(aacMonthly);
  const max = Math.max(...values, 1) * 1.1;

  const xFor = (i: number) => PAD + (i / Math.max(n - 1, 1)) * (WIDTH - PAD * 2);
  const yFor = (v: number) => HEIGHT - PAD - (v / max) * (HEIGHT - PAD * 2);

  const historyPoints = history
    .map((h, i) => (h.actual != null ? `${xFor(i)},${yFor(h.actual)}` : null))
    .filter(Boolean)
    .join(" ");

  const offset = history.length;
  const forecastPoints = forecast
    .map((f, i) => (f.forecast != null ? `${xFor(i + offset)},${yFor(f.forecast)}` : null))
    .filter(Boolean)
    .join(" ");

  const bandTop = forecast.map((f, i) => `${xFor(i + offset)},${yFor(f.q90 ?? f.forecast ?? 0)}`);
  const bandBottom = forecast
    .map((f, i) => `${xFor(i + offset)},${yFor(f.q10 ?? f.forecast ?? 0)}`)
    .reverse();
  const bandPath = [...bandTop, ...bandBottom].join(" ");

  const similarPoints = similarHistory
    ?.map((h, i) => (h.actual != null ? `${xFor(i)},${yFor(h.actual)}` : null))
    .filter(Boolean)
    .join(" ");

  const todayX = xFor(offset - 0.5);

  return (
    <svg width="100%" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="overflow-visible">
      {aacMonthly ? (
        <line x1={PAD} x2={WIDTH - PAD} y1={yFor(aacMonthly)} y2={yFor(aacMonthly)} stroke="var(--color-muted)" strokeDasharray="4 3" strokeWidth={1} />
      ) : null}
      {offset > 0 ? <line x1={todayX} x2={todayX} y1={PAD} y2={HEIGHT - PAD} stroke="var(--color-line-strong)" strokeWidth={1} /> : null}
      {forecast.length > 0 ? <polygon points={bandPath} fill="var(--color-action-bg)" /> : null}
      {similarPoints ? <polyline points={similarPoints} fill="none" stroke="var(--color-violet)" strokeDasharray="3 3" strokeWidth={1.5} /> : null}
      {historyPoints ? <polyline points={historyPoints} fill="none" stroke="var(--color-body)" strokeWidth={1.5} /> : null}
      {forecastPoints ? <polyline points={forecastPoints} fill="none" stroke="var(--color-action)" strokeWidth={1.5} /> : null}
      <line x1={PAD} x2={WIDTH - PAD} y1={HEIGHT - PAD} y2={HEIGHT - PAD} stroke="var(--color-line)" strokeWidth={1} />
    </svg>
  );
}
