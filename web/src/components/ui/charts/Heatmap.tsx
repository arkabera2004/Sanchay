"use client";

import { useState } from "react";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const CELL = 56;
const CELL_H = 40;
const LABEL_W = 110;
const LABEL_H = 24;

/** Row x column heatmap with a colour-scale legend - used for A2's
 * ABC x VED matrix and A3's seasonality index. Cell colour is the
 * action token at an opacity proportional to value within [min, max].
 * `cells` is plain data (not a lookup function) and clicking a cell,
 * when `cellClickParam` is given, sets that URL param to `${row}${col}`
 * itself - everything here stays a client component handling its own
 * navigation, rather than accepting callback props from a server parent. */
export function Heatmap({
  rows,
  cols,
  cells,
  title,
  valueFormat = "plain",
  cellClickParam,
}: {
  rows: string[];
  cols: string[];
  /** `value` drives the colour intensity (and the screen-reader table);
   * `label`, when given, is the short text shown inside the cell
   * instead - a formatted value like "Rs 6,533.7 crore" is too wide to
   * fit a cell, so A2 passes the item count as `label` and the value
   * as `value`. */
  cells: { row: string; col: string; value: number | null; label?: string }[];
  title: string;
  valueFormat?: ValueFormat;
  cellClickParam?: string;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const formatValue = resolveValueFormat(valueFormat);
  const [hoverCell, setHoverCell] = useState<{ row: string; col: string } | null>(null);
  const cellMap = new Map(cells.map((c) => [`${c.row}|${c.col}`, { value: c.value, label: c.label }]));
  const value = (row: string, col: string) => cellMap.get(`${row}|${col}`)?.value ?? null;
  const labelFor = (row: string, col: string) => cellMap.get(`${row}|${col}`)?.label;

  const values = cells.map((c) => c.value).filter((v): v is number => v !== null);
  const min = values.length ? Math.min(...values) : 0;
  const max = values.length ? Math.max(...values) : 1;
  const opacityFor = (v: number) => (max === min ? 0.5 : 0.15 + 0.75 * ((v - min) / (max - min)));

  const width = LABEL_W + cols.length * CELL;
  const height = LABEL_H + rows.length * CELL_H;

  function handleCellClick(row: string, col: string) {
    if (!cellClickParam) return;
    const params = new URLSearchParams(searchParams.toString());
    const key = `${row}${col}`;
    if (params.get(cellClickParam) === key) params.delete(cellClickParam);
    else params.set(cellClickParam, key);
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <div>
      <div role="img" aria-label={title} className="relative">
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
                  <g
                    key={c}
                    style={cellClickParam ? { cursor: "pointer" } : undefined}
                    onClick={() => handleCellClick(r, c)}
                    onMouseEnter={() => setHoverCell({ row: r, col: c })}
                    onMouseLeave={() => setHoverCell(null)}
                    onFocus={() => setHoverCell({ row: r, col: c })}
                    onBlur={() => setHoverCell(null)}
                    tabIndex={0}
                    role="img"
                    aria-label={`${r}, ${c}: ${v === null ? "no data" : formatValue(v)}`}
                  >
                    <rect
                      x={LABEL_W + j * CELL + 2}
                      y={LABEL_H + i * CELL_H + 2}
                      width={CELL - 4}
                      height={CELL_H - 4}
                      rx={4}
                      fill="var(--color-action)"
                      opacity={v === null ? 0.05 : opacityFor(v)}
                      stroke={hoverCell?.row === r && hoverCell?.col === c ? "var(--color-ink)" : "none"}
                      strokeWidth={1.5}
                    />
                    <text
                      x={LABEL_W + j * CELL + CELL / 2}
                      y={LABEL_H + i * CELL_H + CELL_H / 2 + 4}
                      textAnchor="middle"
                      fontSize={11}
                      fill={v !== null && opacityFor(v) > 0.55 ? "white" : "var(--color-ink)"}
                    >
                      {v === null ? "-" : (labelFor(r, c) ?? formatValue(v))}
                    </text>
                  </g>
                );
              })}
            </g>
          ))}
        </svg>
        {hoverCell ? (
          <div
            className="absolute top-0 card px-2 py-1.5 ts-small pointer-events-none"
            style={{ left: `${((LABEL_W + cols.indexOf(hoverCell.col) * CELL + CELL / 2) / width) * 100}%`, transform: "translateX(-50%)" }}
          >
            <div className="font-semibold text-ink">
              {hoverCell.row}, {hoverCell.col}
            </div>
            <div className="text-muted">{value(hoverCell.row, hoverCell.col) === null ? "No data" : formatValue(value(hoverCell.row, hoverCell.col)!)}</div>
          </div>
        ) : null}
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
