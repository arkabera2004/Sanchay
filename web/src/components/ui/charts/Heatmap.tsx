"use client";

import { Fragment, useState } from "react";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { ChartDataTable } from "./ChartDataTable";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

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
  variant = "compact",
  cellPills,
  rowHeaderWidth,
  helperText,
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
  /** "compact" (the default - a dense single-value grid, A3's seasonality
   * index) or "spacious" (a big cell with a count, a value, and an
   * optional control-rule pill - A2's matrix). */
  variant?: "spacious" | "compact";
  /** Spacious only: a short control-rule pill per cell, e.g. "Weekly · tight". */
  cellPills?: Record<string, string>;
  /** Overrides the computed row-header column width. */
  rowHeaderWidth?: number;
  /** Extra text appended to the legend line, e.g. "Count = items · colour = annual value · click a cell to filter the table". */
  helperText?: string;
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

  function handleCellClick(row: string, col: string) {
    if (!cellClickParam) return;
    const params = new URLSearchParams(searchParams.toString());
    const key = `${row}${col}`;
    if (params.get(cellClickParam) === key) params.delete(cellClickParam);
    else params.set(cellClickParam, key);
    router.push(`${pathname}?${params.toString()}`);
  }

  // A plain CSS grid instead of SVG: every data column is `1fr`, so it
  // always fills the card's actual width - too small (an SVG capped below
  // the card, M1's bug) and too big (one stretched past it, the original
  // bug) both stop being possible, since there's no intrinsic SVG size to
  // be wrong relative to the card in the first place.
  if (variant === "spacious") {
    const gridLabelW = rowHeaderWidth ?? 140;
    return (
      <div>
        <div
          role="img"
          aria-label={title}
          className="grid w-full"
          style={{ gridTemplateColumns: `${gridLabelW}px repeat(${cols.length}, 1fr)`, gap: 8 }}
        >
          <div />
          {cols.map((c) => (
            <div key={c} className="flex flex-col items-center justify-end pb-1 text-center">
              <span className="ts-body font-semibold text-ink">{c}</span>
              {colCaptions?.[c] ? <span className="ts-small text-muted leading-tight">{colCaptions[c]}</span> : null}
            </div>
          ))}
          {rows.map((r) => (
            <Fragment key={r}>
              <div className="flex flex-col items-end justify-center pr-2 text-right">
                <span className="ts-body font-semibold text-ink">{r}</span>
                {rowCaptions?.[r] ? <span className="ts-small text-muted leading-tight">{rowCaptions[r]}</span> : null}
              </div>
              {cols.map((c) => {
                const v = value(r, c);
                const key = `${r}${c}`;
                const step = v === null ? 1 : stepFor(v);
                const darkText = step >= 4;
                const isSelected = selectedCell === key;
                const isHovered = hoverCell?.row === r && hoverCell?.col === c;
                const below = rows.indexOf(r) === 0;
                const alignRight = cols.indexOf(c) === cols.length - 1;
                return (
                  <div
                    key={c}
                    role={cellClickParam ? "button" : "img"}
                    tabIndex={0}
                    aria-label={`${r}, ${c}: ${v === null ? "no items" : formatValue(v)}`}
                    aria-pressed={cellClickParam ? isSelected : undefined}
                    onClick={() => handleCellClick(r, c)}
                    onMouseEnter={() => setHoverCell({ row: r, col: c })}
                    onMouseLeave={() => setHoverCell(null)}
                    onFocus={() => setHoverCell({ row: r, col: c })}
                    onBlur={() => setHoverCell(null)}
                    className="relative flex flex-col justify-between"
                    style={{
                      height: "clamp(96px, 9vw, 120px)",
                      padding: 14,
                      borderRadius: "var(--radius-card)",
                      background: `var(--color-heat-${step})`,
                      border: isSelected ? "2px solid var(--color-action)" : isHovered ? "2px solid var(--color-ink)" : "2px solid transparent",
                      cursor: cellClickParam ? "pointer" : "default",
                    }}
                  >
                    {isSelected ? (
                      <div className="absolute inset-0 pointer-events-none" style={{ background: "var(--color-action-bg)", opacity: 0.35, borderRadius: "var(--radius-card)" }} />
                    ) : null}
                    <div>
                      <div className="text-[28px] font-semibold leading-none tabular-nums" style={{ color: darkText ? "white" : "var(--color-ink)" }}>
                        {v === null ? "0" : (labelFor(r, c) ?? formatValue(v))}
                      </div>
                      {v !== null && labelFor(r, c) !== undefined && labelFor(r, c) !== formatValue(v) ? (
                        <div className="ts-body mt-1" style={{ color: darkText ? "rgba(255,255,255,0.8)" : "var(--color-muted)" }}>
                          {formatValue(v)}
                        </div>
                      ) : null}
                    </div>
                    {cellPills?.[key] ? (
                      <span
                        className="ts-small self-start px-2 py-0.5 rounded-full"
                        style={{ background: darkText ? "rgba(255,255,255,0.2)" : "rgba(255,255,255,0.6)", color: darkText ? "white" : "var(--color-ink)" }}
                      >
                        {cellPills[key]}
                      </span>
                    ) : null}
                    {isHovered ? (
                      <div
                        className="absolute z-10 rounded-lg px-2 py-1.5 ts-small pointer-events-none whitespace-nowrap"
                        style={{
                          background: "var(--color-ink)",
                          color: "white",
                          ...(below ? { top: "100%", marginTop: 6 } : { bottom: "100%", marginBottom: 6 }),
                          ...(alignRight ? { right: 0 } : { left: 0 }),
                        }}
                      >
                        <div className="font-semibold">
                          {r}, {c}
                        </div>
                        <div className="text-white/80">{v === null ? "No items" : formatValue(v)}</div>
                      </div>
                    ) : null}
                  </div>
                );
              })}
            </Fragment>
          ))}
        </div>
        <div className="flex items-center gap-2 mt-2 ts-small text-muted flex-wrap">
          <span>{legendLabel}</span>
          <span>Low</span>
          <span className="flex h-2 w-20 rounded-full overflow-hidden">
            {[1, 2, 3, 4, 5].map((step) => (
              <span key={step} className="flex-1" style={{ backgroundColor: `var(--color-heat-${step})` }} />
            ))}
          </span>
          <span>High</span>
          {helperText ? <span>· {helperText}</span> : null}
        </div>
        <ChartDataTable
          caption={title}
          columns={["", ...cols]}
          rows={rows.map((r) => [r, ...cols.map((c) => { const v = value(r, c); return v === null ? "0" : formatValue(v); })])}
        />
      </div>
    );
  }

  // Dense single-value grid (A3's seasonality index) - same `1fr` columns
  // as the spacious variant above, a fixed 32px row height, one small
  // value per cell.
  if (variant === "compact") {
    return (
      <div>
        <div
          role="img"
          aria-label={title}
          className="grid w-full"
          style={{ gridTemplateColumns: `${LABEL_W}px repeat(${cols.length}, 1fr)`, gap: 2 }}
        >
          <div />
          {cols.map((c) => (
            <div key={c} className="flex items-end justify-center pb-1">
              <span className="ts-small font-semibold text-ink">{c}</span>
            </div>
          ))}
          {rows.map((r) => (
            <Fragment key={r}>
              <div className="flex items-center justify-end pr-2" style={{ height: 32 }}>
                <span className="ts-small font-medium text-ink truncate">{r}</span>
              </div>
              {cols.map((c) => {
                const v = value(r, c);
                const step = v === null ? 1 : stepFor(v);
                const darkText = step >= 4;
                const isSelected = selectedCell === `${r}${c}`;
                const isHovered = hoverCell?.row === r && hoverCell?.col === c;
                return (
                  <div
                    key={c}
                    role={cellClickParam ? "button" : "img"}
                    tabIndex={0}
                    aria-label={`${r}, ${c}: ${v === null ? "no items" : formatValue(v)}`}
                    aria-pressed={cellClickParam ? isSelected : undefined}
                    onClick={() => handleCellClick(r, c)}
                    onMouseEnter={() => setHoverCell({ row: r, col: c })}
                    onMouseLeave={() => setHoverCell(null)}
                    onFocus={() => setHoverCell({ row: r, col: c })}
                    onBlur={() => setHoverCell(null)}
                    className="relative flex items-center justify-center"
                    style={{
                      height: 32,
                      borderRadius: "var(--radius-card)",
                      background: `var(--color-heat-${step})`,
                      border: isSelected ? "2px solid var(--color-action)" : isHovered ? "2px solid var(--color-ink)" : "2px solid transparent",
                      cursor: cellClickParam ? "pointer" : "default",
                    }}
                  >
                    {isSelected ? (
                      <div className="absolute inset-0 pointer-events-none" style={{ background: "var(--color-action-bg)", opacity: 0.35, borderRadius: "var(--radius-card)" }} />
                    ) : null}
                    <span className="text-[12px] tabular-nums" style={{ color: darkText ? "white" : "var(--color-ink)" }}>
                      {v === null ? "0" : (labelFor(r, c) ?? formatValue(v))}
                    </span>
                  </div>
                );
              })}
            </Fragment>
          ))}
        </div>
        <div className="flex items-center gap-2 mt-2 ts-small text-muted flex-wrap">
          <span>{legendLabel}</span>
          <span>Low</span>
          <span className="flex h-2 w-20 rounded-full overflow-hidden">
            {[1, 2, 3, 4, 5].map((step) => (
              <span key={step} className="flex-1" style={{ backgroundColor: `var(--color-heat-${step})` }} />
            ))}
          </span>
          <span>High</span>
          {helperText ? <span>· {helperText}</span> : null}
        </div>
        <ChartDataTable
          caption={title}
          columns={["", ...cols]}
          rows={rows.map((r) => [r, ...cols.map((c) => { const v = value(r, c); return v === null ? "0" : formatValue(v); })])}
        />
      </div>
    );
  }

}
