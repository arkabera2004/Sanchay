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
  if (data.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }
  const totals = data.map((d) => segmentKeys.reduce((sum, k) => sum + (d.segments[k] ?? 0), 0));
  const max = Math.max(...totals, 1) * 1.05;
  const yTicks = [0, max / 2, max];
  const barWidth = (WIDTH - PAD_LEFT - PAD) / data.length;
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
      <div role="img" aria-label={title}>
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
            const x = PAD_LEFT + i * barWidth + barWidth * 0.15;
            const w = barWidth * 0.7;
            let cumulative = 0;
            return (
              <g key={d.label}>
                {segmentKeys.map((k) => {
                  const v = d.segments[k] ?? 0;
                  const yTop = yFor(cumulative + v);
                  const yBottom = yFor(cumulative);
                  cumulative += v;
                  return <rect key={k} x={x} y={yTop} width={w} height={Math.max(0, yBottom - yTop)} fill={segmentColors[k]} />;
                })}
                <text x={x + w / 2} y={chartHeight - 4} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
                  {d.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <ChartDataTable
        caption={title}
        columns={["Label", ...segmentKeys]}
        rows={data.map((d) => [d.label, ...segmentKeys.map((k) => formatValue(d.segments[k] ?? 0))])}
      />
    </div>
  );
}
