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

const ABC_ROWS = ["A", "B", "C"];
const VED_COLS = ["V", "E", "D"];

function hrefForPage(filters: AnalyticsFilters & { cell?: string }, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.cell) params.set("cell", filters.cell);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  params.set("page", String(page));
  return `/analytics/abc-ved?${params.toString()}`;
}

export function AbcVed({ data, filters, page }: { data: AbcVedOut; filters: AnalyticsFilters & { cell?: string }; page: number }) {
  const noData = data.matrix.length === 0 && data.table.total === 0;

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

          <div className="grid grid-cols-[2fr_1fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">ABC x VED matrix</h2>
              <Heatmap
                title="Item count and value by ABC x VED cell"
                rows={ABC_ROWS}
                cols={VED_COLS}
                cells={data.matrix.map((c) => ({ row: c.abc, col: c.ved, value: c.value, label: String(c.count) }))}
                valueFormat="money"
                cellClickParam="cell"
              />
              <p className="ts-small text-muted mt-2">Number is item count; colour is annual value. Click a cell to filter the table below to it.</p>
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Control guide</h2>
              <table className="w-full ts-small">
                <tbody>
                  {Object.entries(data.control_guide).map(([cell, guide]) => (
                    <tr key={cell} className="border-t border-line first:border-t-0">
                      <td className="py-1.5 pr-2">
                        <Chip>{cell}</Chip>
                      </td>
                      <td className="py-1.5 text-muted">{guide}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">
                Items {filters.cell ? <span className="text-muted font-normal">in {filters.cell}</span> : null}
              </h2>
              <ExportCsvButton page="abc-ved" table="table" filters={filters} />
            </div>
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

          <div className="flex items-center justify-end gap-2">
            {page > 1 ? (
              <Link className="btn-secondary" href={hrefForPage(filters, page - 1)}>
                Previous
              </Link>
            ) : null}
            {page * 10 < data.table.total ? (
              <Link className="btn-secondary" href={hrefForPage(filters, page + 1)}>
                Next
              </Link>
            ) : null}
          </div>
        </>
      )}
    </div>
  );
}
