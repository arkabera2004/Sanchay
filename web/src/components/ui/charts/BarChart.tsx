import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const WIDTH = 760;
const HEIGHT = 200;
const PAD_LEFT = 80;
const PAD = 24;

/** Single-series bar chart with axis labels - used for A3's issues per
 * 100 wagons by depot and A5's value due by month. */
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
  if (data.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }
  const max = Math.max(...data.map((d) => d.value), 1) * 1.05;
  const yTicks = [0, max / 2, max];
  const barWidth = (WIDTH - PAD_LEFT - PAD) / data.length;
  const yFor = (v: number) => HEIGHT - PAD - (v / max) * (HEIGHT - PAD * 2);

  return (
    <div>
      <div role="img" aria-label={title}>
        <svg width="100%" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} aria-hidden="true">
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
            const y = yFor(d.value);
            return (
              <g key={d.label}>
                <rect x={x} y={y} width={w} height={HEIGHT - PAD - y} fill="var(--color-action)" rx={2} />
                <text x={x + w / 2} y={HEIGHT - 4} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
                  {d.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <ChartDataTable caption={title} columns={["Label", "Value"]} rows={data.map((d) => [d.label, formatValue(d.value)])} />
    </div>
  );
}
