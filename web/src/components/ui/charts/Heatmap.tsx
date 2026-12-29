"use client";

import { useState } from "react";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const CELL = 104;
const CELL_H = 68;
const LABEL_H = 40;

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
  rowCaptions,
  colCaptions,
  legendLabel = "Value",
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
  /** One-line caption shown under a row/column's letter, e.g. "Top 70% value". */
  rowCaptions?: Record<string, string>;
  colCaptions?: Record<string, string>;
  /** What the colour scale measures, shown in the legend line - "Value" by default. */
  legendLabel?: string;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const formatValue = resolveValueFormat(valueFormat);
  const [hoverCell, setHoverCell] = useState<{ row: string; col: string } | null>(null);
  const cellMap = new Map(cells.map((c) => [`${c.row}|${c.col}`, { value: c.value, label: c.label }]));
  const value = (row: string, col: string) => cellMap.get(`${row}|${col}`)?.value ?? null;
  const labelFor = (row: string, col: string) => cellMap.get(`${row}|${col}`)?.label;
  const selectedCell = cellClickParam ? searchParams.get(cellClickParam) : null;

  const values = cells.map((c) => c.value).filter((v): v is number => v !== null);
  const min = values.length ? Math.min(...values) : 0;
  const max = values.length ? Math.max(...values) : 1;
  // 5-step sequential ramp (--color-heat-1..5, lightest to darkest) instead
  // of a single hue at varying opacity - steps 4-5 need white text to stay
  // readable, so a cell carries a discrete step number, not a continuous one.
  const stepFor = (v: number) => (max === min ? 3 : 1 + Math.min(4, Math.floor(((v - min) / (max - min)) * 5)));

  // Row labels range from a single ABC letter (plus a short caption) to a
  // full family name ("Pivot and liner parts") - size the label column to
  // whichever text is actually longest instead of a single fixed width.
  const labelChars = Math.max(...rows.map((r) => Math.max(r.length, rowCaptions?.[r]?.length ?? 0)));
  const LABEL_W = Math.max(64, Math.min(160, labelChars * 6 + 24));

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
      <div role="img" aria-label={title} className="relative inline-block" style={{ maxWidth: width }}>
        {/* Intrinsic pixel size, never stretched past it - only width:100%
            would let a tiny viewBox scale up to fill a wide card, which is
            what made every number here bigger than the stat-card ones. The
            wrapper shares that same max-width (inline-block, not a plain
            block div that would fill the card) so the tooltip's percentage
            positioning lines up with the svg's actual rendered box. */}
        <svg width="100%" style={{ maxWidth: width }} viewBox={`0 0 ${width} ${height}`}>
          {cols.map((c, j) => (
            <g key={c}>
              <text x={LABEL_W + j * CELL + CELL / 2} y={LABEL_H - 20} textAnchor="middle" fontSize={13} fontWeight={600} fill="var(--color-ink)">
                {c}
              </text>
              {colCaptions?.[c] ? (
                <text x={LABEL_W + j * CELL + CELL / 2} y={LABEL_H - 6} textAnchor="middle" fontSize={11} fill="var(--color-muted)">
                  {colCaptions[c]}
                </text>
              ) : null}
            </g>
          ))}
          {rows.map((r, i) => (
            <g key={r}>
              <text x={LABEL_W - 10} y={LABEL_H + i * CELL_H + CELL_H / 2 - 2} textAnchor="end" fontSize={13} fontWeight={600} fill="var(--color-ink)">
                {r}
              </text>
              {rowCaptions?.[r] ? (
                <text x={LABEL_W - 10} y={LABEL_H + i * CELL_H + CELL_H / 2 + 12} textAnchor="end" fontSize={11} fill="var(--color-muted)">
                  {rowCaptions[r]}
                </text>
              ) : null}
              {cols.map((c, j) => {
                const v = value(r, c);
                const step = v === null ? 1 : stepFor(v);
                const darkText = step >= 4;
                const isSelected = selectedCell === `${r}${c}`;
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
                    role={cellClickParam ? "button" : "img"}
                    aria-label={`${r}, ${c}: ${v === null ? "no items" : formatValue(v)}`}
                    aria-pressed={cellClickParam ? isSelected : undefined}
                  >
                    <rect
                      x={LABEL_W + j * CELL + 3}
                      y={LABEL_H + i * CELL_H + 3}
                      width={CELL - 6}
                      height={CELL_H - 6}
                      rx={12}
                      fill={`var(--color-heat-${step})`}
                      stroke={isSelected ? "var(--color-action)" : hoverCell?.row === r && hoverCell?.col === c ? "var(--color-ink)" : "none"}
                      strokeWidth={isSelected ? 2 : 1.5}
                    />
                    {isSelected ? (
                      <rect
                        x={LABEL_W + j * CELL + 3}
                        y={LABEL_H + i * CELL_H + 3}
                        width={CELL - 6}
                        height={CELL_H - 6}
                        rx={12}
                        fill="var(--color-action-bg)"
                        opacity={0.35}
                        pointerEvents="none"
                      />
                    ) : null}
                    <text
                      x={LABEL_W + j * CELL + CELL / 2}
                      y={LABEL_H + i * CELL_H + CELL_H / 2 - 2}
                      textAnchor="middle"
                      fontSize={20}
                      fontWeight={600}
                      fill={darkText ? "white" : "var(--color-ink)"}
                    >
                      {v === null ? "0" : (labelFor(r, c) ?? formatValue(v))}
                    </text>
                    {v !== null && labelFor(r, c) !== undefined && labelFor(r, c) !== formatValue(v) ? (
                      <text
                        x={LABEL_W + j * CELL + CELL / 2}
                        y={LABEL_H + i * CELL_H + CELL_H / 2 + 16}
                        textAnchor="middle"
                        fontSize={12}
                        fill={darkText ? "white" : "var(--color-muted)"}
                      >
                        {formatValue(v)}
                      </text>
                    ) : null}
                  </g>
                );
              })}
            </g>
          ))}
        </svg>
        {hoverCell ? (
          (() => {
            const i = rows.indexOf(hoverCell.row);
            const j = cols.indexOf(hoverCell.col);
            // Beside the cell, never over the header row: below the cell
            // for row 0 (there's no room above it without covering the
            // column headers), above it otherwise. Left/right edges flip
            // the same way so the tooltip never runs off the card either.
            const below = i === 0;
            const alignRight = j === cols.length - 1;
            return (
              <div
                className="absolute z-10 rounded-lg px-2 py-1.5 ts-small pointer-events-none whitespace-nowrap"
                style={{
                  background: "var(--color-ink)",
                  color: "white",
                  top: `${((LABEL_H + i * CELL_H + (below ? CELL_H : 0)) / height) * 100}%`,
                  left: `${((LABEL_W + j * CELL + (alignRight ? CELL : 0)) / width) * 100}%`,
                  transform: `translate(${alignRight ? "-100%" : "0"}, ${below ? "6px" : "calc(-100% - 6px)"})`,
                }}
              >
                <div className="font-semibold">
                  {hoverCell.row}, {hoverCell.col}
                </div>
                <div className="text-white/80">{value(hoverCell.row, hoverCell.col) === null ? "No items" : formatValue(value(hoverCell.row, hoverCell.col)!)}</div>
              </div>
            );
          })()
        ) : null}
      </div>
      <div className="flex items-center gap-2 mt-2 ts-small text-muted">
        <span>{legendLabel}</span>
        <span>Low</span>
        <span className="flex h-2 w-20 rounded-full overflow-hidden">
          {[1, 2, 3, 4, 5].map((step) => (
            <span key={step} className="flex-1" style={{ backgroundColor: `var(--color-heat-${step})` }} />
          ))}
        </span>
        <span>High</span>
      </div>
      <ChartDataTable
        caption={title}
        columns={["", ...cols]}
        rows={rows.map((r) => [r, ...cols.map((c) => { const v = value(r, c); return v === null ? "0" : formatValue(v); })])}
      />
    </div>
  );
}
