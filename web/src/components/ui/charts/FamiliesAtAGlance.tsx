"use client";

import { useState } from "react";
import { formatQtyIndian } from "@/lib/format";

type Row = { family: string; issues_12mo: number; share_pct: number; change_pct: number; peak_month: string | null; sparkline: number[] };
type SortKey = "family" | "issues_12mo" | "share_pct" | "change_pct" | "peak_month";

function Th({
  label,
  k,
  align = "left",
  sortKey,
  sortDir,
  onSort,
}: {
  label: string;
  k: SortKey;
  align?: "left" | "right";
  sortKey: SortKey;
  sortDir: "asc" | "desc";
  onSort: (k: SortKey) => void;
}) {
  const active = sortKey === k;
  return (
    <th className={`py-2 px-2 font-semibold ${align === "right" ? "text-right" : ""}`}>
      <button type="button" onClick={() => onSort(k)} className={`inline-flex items-center gap-1 hover:text-ink ${align === "right" ? "flex-row-reverse" : ""}`}>
        {label}
        <span className="text-[9px] w-2.5 inline-block text-action">{active ? (sortDir === "asc" ? "▲" : "▼") : ""}</span>
      </button>
    </th>
  );
}

function Sparkline({ values }: { values: number[] }) {
  const max = Math.max(...values, 1);
  const w = 60;
  const h = 20;
  const points = values.map((v, i) => `${(i / Math.max(values.length - 1, 1)) * w},${h - (v / max) * h}`).join(" ");
  return (
    <svg width={w} height={h} aria-hidden="true">
      <polyline points={points} fill="none" stroke="var(--color-action)" strokeWidth={1.5} />
    </svg>
  );
}

/** U1 - the table half of the "Monthly issues by family" replacement:
 * one row per family (every family, not a top-N subset), sortable by
 * every column client-side (this list is already small and fully
 * loaded, not paginated). Clicking a row sets the trend chart's
 * Family select above it. */
export function FamiliesAtAGlance({ rows, onRowClick }: { rows: Row[]; onRowClick?: (family: string) => void }) {
  const [sortKey, setSortKey] = useState<SortKey>("issues_12mo");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");

  function sortBy(key: SortKey) {
    if (key === sortKey) setSortDir((d) => (d === "desc" ? "asc" : "desc"));
    else {
      setSortKey(key);
      setSortDir("desc");
    }
  }

  const sorted = [...rows].sort((a, b) => {
    const av = a[sortKey] ?? "";
    const bv = b[sortKey] ?? "";
    const cmp = typeof av === "string" ? av.localeCompare(String(bv)) : (av as number) - (bv as number);
    return sortDir === "asc" ? cmp : -cmp;
  });

  return (
    <table className="w-full ts-body">
      <thead>
        <tr className="ts-table-header text-muted text-left">
          <Th label="Family" k="family" sortKey={sortKey} sortDir={sortDir} onSort={sortBy} />
          <Th label="Issues (12mo)" k="issues_12mo" align="right" sortKey={sortKey} sortDir={sortDir} onSort={sortBy} />
          <Th label="Share of total" k="share_pct" align="right" sortKey={sortKey} sortDir={sortDir} onSort={sortBy} />
          <Th label="Change vs prior 12mo" k="change_pct" align="right" sortKey={sortKey} sortDir={sortDir} onSort={sortBy} />
          <Th label="Peak month" k="peak_month" sortKey={sortKey} sortDir={sortDir} onSort={sortBy} />
          <th className="py-2 px-2 font-semibold">Trend</th>
        </tr>
      </thead>
      <tbody>
        {sorted.map((r) => (
          <tr
            key={r.family}
            className="border-t border-line hover:bg-surface-2 cursor-pointer"
            onClick={() => onRowClick?.(r.family)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") onRowClick?.(r.family);
            }}
          >
            <td className="py-2.5 px-2 font-medium">{r.family}</td>
            <td className="py-2.5 px-2 text-right">{formatQtyIndian(r.issues_12mo)}</td>
            <td className="py-2.5 px-2 text-right">
              <div className="flex items-center justify-end gap-2">
                <span className="w-16 h-1.5 rounded-full bg-surface-2 overflow-hidden inline-block">
                  <span className="h-full bg-action block" style={{ width: `${Math.min(100, r.share_pct * 100)}%` }} />
                </span>
                <span className="w-10 text-right">{(r.share_pct * 100).toFixed(0)}%</span>
              </div>
            </td>
            <td className={`py-2.5 px-2 text-right ${r.change_pct > 0 ? "text-pass" : r.change_pct < 0 ? "text-fail" : "text-muted"}`}>
              {r.change_pct > 0 ? "▲ +" : r.change_pct < 0 ? "▼ " : ""}
              {(r.change_pct * 100).toFixed(0)}%
            </td>
            <td className="py-2.5 px-2 text-muted">{r.peak_month ? r.peak_month.slice(0, 7) : "-"}</td>
            <td className="py-2.5 px-2">
              <Sparkline values={r.sparkline} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
