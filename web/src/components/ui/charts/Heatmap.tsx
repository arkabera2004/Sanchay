import { ChartDataTable } from "./ChartDataTable";

const CELL = 56;
const CELL_H = 40;
const LABEL_W = 110;
const LABEL_H = 24;

/** Row x column heatmap with a colour-scale legend - used for A2's
 * ABC x VED matrix and A3's seasonality index. Cell colour is the
 * action token at an opacity proportional to value within [min, max]. */
export function Heatmap({
  rows,
  cols,
  value,
  title,
  formatValue = (v: number) => v.toFixed(2),
  onCellClick,
}: {
  rows: string[];
  cols: string[];
  value: (row: string, col: string) => number | null;
  title: string;
  formatValue?: (v: number) => string;
  onCellClick?: (row: string, col: string) => void;
}) {
  const values = rows.flatMap((r) => cols.map((c) => value(r, c)).filter((v): v is number => v !== null));
  const min = values.length ? Math.min(...values) : 0;
  const max = values.length ? Math.max(...values) : 1;
  const opacityFor = (v: number) => (max === min ? 0.5 : 0.15 + 0.75 * ((v - min) / (max - min)));

  const width = LABEL_W + cols.length * CELL;
  const height = LABEL_H + rows.length * CELL_H;

  return (
    <div>
      <div role="img" aria-label={title}>
        <svg width="100%" viewBox={`0 0 ${width} ${height}`} aria-hidden="true">
          {cols.map((c, j) => (
            <text key={c} x={LABEL_W + j * CELL + CELL / 2} y={LABEL_H - 6} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
              {c}
            </text>
          ))}
          {rows.map((r, i) => (
            <g key={r}>
              <text x={LABEL_W - 10} y={LABEL_H + i * CELL_H + CELL_H / 2 + 4} textAnchor="end" fontSize={11} fill="var(--color-muted)">
                {r}
              </text>
              {cols.map((c, j) => {
                const v = value(r, c);
                return (
                  <g key={c} style={onCellClick ? { cursor: "pointer" } : undefined} onClick={() => onCellClick?.(r, c)}>
                    <rect
                      x={LABEL_W + j * CELL + 2}
                      y={LABEL_H + i * CELL_H + 2}
                      width={CELL - 4}
                      height={CELL_H - 4}
                      rx={4}
                      fill="var(--color-action)"
                      opacity={v === null ? 0.05 : opacityFor(v)}
                    />
                    <text
                      x={LABEL_W + j * CELL + CELL / 2}
                      y={LABEL_H + i * CELL_H + CELL_H / 2 + 4}
                      textAnchor="middle"
                      fontSize={11}
                      fill={v !== null && opacityFor(v) > 0.55 ? "white" : "var(--color-ink)"}
                    >
                      {v === null ? "-" : formatValue(v)}
                    </text>
                  </g>
                );
              })}
            </g>
          ))}
        </svg>
      </div>
      <div className="flex items-center gap-2 mt-2 ts-small text-muted">
        <span>Low</span>
        <span className="flex h-2 w-24 rounded-full overflow-hidden">
          {[0.15, 0.35, 0.55, 0.75, 0.9].map((o) => (
            <span key={o} className="flex-1" style={{ backgroundColor: "var(--color-action)", opacity: o }} />
          ))}
        </span>
        <span>High</span>
      </div>
      <ChartDataTable
        caption={title}
        columns={["", ...cols]}
        rows={rows.map((r) => [r, ...cols.map((c) => { const v = value(r, c); return v === null ? "-" : formatValue(v); })])}
      />
    </div>
  );
}
