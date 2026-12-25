import { ChartDataTable } from "./ChartDataTable";

const SIZE = 160;
const STROKE = 28;
const RADIUS = (SIZE - STROKE) / 2;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

/** Donut chart for a value's share across a small set of named
 * segments - used for A1's healthy/at-risk/surplus/non-moving split. */
export function Donut({
  segments,
  title,
  centerLabel,
}: {
  segments: { label: string; value: number; color: string }[];
  title: string;
  centerLabel?: string;
}) {
  const total = segments.reduce((sum, s) => sum + s.value, 0);
  if (total === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }
  const arcs = segments.reduce<({ label: string; value: number; color: string; fraction: number; dash: number; offset: number })[]>((acc, s) => {
    const fraction = s.value / total;
    const dash = fraction * CIRCUMFERENCE;
    const offset = acc.length ? acc[acc.length - 1].offset + acc[acc.length - 1].dash : 0;
    return [...acc, { ...s, fraction, dash, offset }];
  }, []);

  return (
    <div className="flex items-center gap-5">
      <div role="img" aria-label={title} className="relative shrink-0" style={{ width: SIZE, height: SIZE }}>
        <svg width={SIZE} height={SIZE} viewBox={`0 0 ${SIZE} ${SIZE}`} aria-hidden="true">
          <g transform={`rotate(-90 ${SIZE / 2} ${SIZE / 2})`}>
            {arcs.map((a) => (
              <circle
                key={a.label}
                cx={SIZE / 2}
                cy={SIZE / 2}
                r={RADIUS}
                fill="none"
                stroke={a.color}
                strokeWidth={STROKE}
                strokeDasharray={`${a.dash} ${CIRCUMFERENCE - a.dash}`}
                strokeDashoffset={-a.offset}
              />
            ))}
          </g>
        </svg>
        {centerLabel ? (
          <div className="absolute inset-0 flex items-center justify-center ts-small font-semibold text-ink text-center px-4">{centerLabel}</div>
        ) : null}
      </div>
      <div className="flex flex-col gap-1.5">
        {arcs.map((a) => (
          <span key={a.label} className="flex items-center gap-2 ts-small">
            <span className="w-2.5 h-2.5 rounded-full inline-block shrink-0" style={{ backgroundColor: a.color }} />
            <span className="text-muted">{a.label}</span>
            <span className="font-semibold text-ink">{Math.round(a.fraction * 100)}%</span>
          </span>
        ))}
      </div>
      <ChartDataTable
        caption={title}
        columns={["Segment", "Value", "Share"]}
        rows={arcs.map((a) => [a.label, a.value.toLocaleString("en-IN"), `${Math.round(a.fraction * 100)}%`])}
      />
    </div>
  );
}
