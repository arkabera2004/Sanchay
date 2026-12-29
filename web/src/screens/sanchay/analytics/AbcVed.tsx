import Link from "next/link";
import { formatMoneyIndian } from "@/lib/format";
import type { AbcVedOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { Chip } from "@/components/ui/Chip";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { Heatmap } from "@/components/ui/charts/Heatmap";
import { SortTh } from "@/components/ui/SortableTable";
import { Pagination } from "@/components/ui/Pagination";

const ABC_ROWS = ["A", "B", "C"];
const VED_COLS = ["V", "E", "D"];
const ABC_CAPTIONS: Record<string, string> = { A: "Top 70% value", B: "Next 20%", C: "Last 10%" };
const VED_CAPTIONS: Record<string, string> = { V: "Vital & safety", E: "Essential", D: "Desirable" };

export function AbcVed({
  data,
  filters,
  page,
  pageSize,
}: {
  data: AbcVedOut;
  filters: AnalyticsFilters & { cell?: string };
  page: number;
  pageSize: number;
}) {
  const noData = data.matrix.length === 0 && data.table.total === 0;

  // The matrix writes the selected cell as a single "BD"-style key - toggle
  // just that param (keep every other filter) for both the Control guide
  // rows and the chip's clear link (passing the already-selected key clears it).
  function cellHref(key: string) {
    const params = new URLSearchParams(Object.entries(filters).filter(([k, v]) => k !== "cell" && v != null) as [string, string][]);
    if (filters.cell !== key) params.set("cell", key);
    return `/analytics/abc-ved${params.toString() ? `?${params}` : ""}`;
  }
  const clearCellHref = filters.cell ? cellHref(filters.cell) : "/analytics/abc-ved";

  // Colour each Control guide row's cell chip the same as its matrix cell.
  const matrixValues = data.matrix.map((m) => m.value);
  const matrixMin = matrixValues.length ? Math.min(...matrixValues) : 0;
  const matrixMax = matrixValues.length ? Math.max(...matrixValues) : 1;
  const stepFor = (v: number) => (matrixMax === matrixMin ? 3 : 1 + Math.min(4, Math.floor(((v - matrixMin) / (matrixMax - matrixMin)) * 5)));
  const matrixByCell = new Map(data.matrix.map((m) => [`${m.abc}${m.ved}`, m]));

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">ABC-VED analysis</h1>
          <p className="text-body mt-1">Which items deserve the tightest control.</p>
        </div>
        <ExportCsvButton page="abc-ved" table="table" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      {noData ? (
        <div className="card p-10 flex flex-col items-center gap-2 text-center">
          <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
            <AppIcon name="search" className="w-5 h-5 text-muted" />
          </span>
          <p className="font-semibold">No items match these filters</p>
          <Link href="/analytics/abc-ved" className="btn-secondary mt-2">
            Clear filters
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="A items" value={String(data.stat_cards.a_items.count)} subtext={formatMoneyIndian(data.stat_cards.a_items.value)} />
            <StatCard label="V items" value={String(data.stat_cards.v_items.count)} subtext={formatMoneyIndian(data.stat_cards.v_items.value)} />
            <StatCard label="AV items" value={String(data.stat_cards.av_items.count)} subtext={formatMoneyIndian(data.stat_cards.av_items.value)} />
            <StatCard label="CD items" value={String(data.stat_cards.cd_items.count)} subtext={formatMoneyIndian(data.stat_cards.cd_items.value)} />
          </div>

          <div className="grid grid-cols-[3fr_2fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">ABC x VED matrix</h2>
              <Heatmap
                title="Item count and value by ABC x VED cell"
                rows={ABC_ROWS}
                cols={VED_COLS}
                cells={data.matrix.map((c) => ({ row: c.abc, col: c.ved, value: c.value, label: String(c.count) }))}
                valueFormat="money"
                cellClickParam="cell"
                rowCaptions={ABC_CAPTIONS}
                colCaptions={VED_CAPTIONS}
                legendLabel="Annual value"
              />
              <p className="ts-small text-muted mt-2">Number is item count; colour is annual value. Click a cell to filter the table below to it.</p>
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Control guide</h2>
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <th className="py-2 px-2 font-semibold">Cell</th>
                    <th className="py-2 px-2 font-semibold">Review</th>
                    <th className="py-2 px-2 font-semibold">Control</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(data.control_guide).map(([cell, guide]) => {
                    const [review, control] = guide.split(", ");
                    const matrixValue = matrixByCell.get(cell)?.value;
                    const step = matrixValue != null ? stepFor(matrixValue) : 1;
                    const darkText = step >= 4;
                    const isSelected = filters.cell === cell;
                    return (
                      <tr key={cell} className={`border-t border-line first:border-t-0 ${isSelected ? "bg-action-bg" : ""}`}>
                        <td className="py-2.5 px-2">
                          <Link href={cellHref(cell)} className="flex items-center gap-2">
                            <span
                              className="w-7 h-7 rounded-md flex items-center justify-center font-semibold text-xs shrink-0"
                              style={{ background: `var(--color-heat-${step})`, color: darkText ? "white" : "var(--color-ink)" }}
                            >
                              {cell}
                            </span>
                          </Link>
                        </td>
                        <td className="py-2.5 px-2">{review}</td>
                        <td className="py-2.5 px-2 text-muted">{control}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Items</h2>
              <ExportCsvButton page="abc-ved" table="table" filters={filters} />
            </div>
            {filters.cell ? (
              <Link
                href={clearCellHref}
                className="chip bg-action-bg text-action inline-flex items-center gap-1.5 mb-3 w-fit"
              >
                Showing {filters.cell[0]} · {filters.cell[1]} — {data.table.total} items
                <span aria-hidden>✕</span>
              </Link>
            ) : null}
            {data.table.rows.length === 0 ? (
              <p className="ts-small text-muted">No items match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" />
                    <SortTh label="Family" sortKey="family" />
                    <SortTh label="ABC" sortKey="abc_class" />
                    <SortTh label="VED" sortKey="ved_class" />
                    <SortTh label="Annual value" align="right" sortKey="annual_value" />
                    <SortTh label="Service level" align="right" sortKey="service_level" />
                    <SortTh label="Review cadence" sortKey="review_period" />
                    <SortTh label="Stock value" align="right" sortKey="stock_value" />
                  </tr>
                </thead>
                <tbody>
                  {data.table.rows.map((r) => (
                    <tr key={r.pl_number} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link
                          href={filters.depot ? `/items/${encodeURIComponent(r.pl_number)}/${filters.depot}` : `/items?q=${encodeURIComponent(r.pl_number)}`}
                          className="hover:underline"
                        >
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{r.family}</td>
                      <td className="py-2.5 px-2">
                        <Chip>{r.abc_class}</Chip>
                      </td>
                      <td className="py-2.5 px-2">
                        <Chip>{r.ved_class}</Chip>
                      </td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.annual_value)}</td>
                      <td className="py-2.5 px-2 text-right">{r.service_level != null ? `${(r.service_level * 100).toFixed(0)}%` : "-"}</td>
                      <td className="py-2.5 px-2">{r.review_period ?? "-"}</td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.stock_value)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <Pagination total={data.table.total} page={page} pageSize={pageSize} />
        </>
      )}
    </div>
  );
}
