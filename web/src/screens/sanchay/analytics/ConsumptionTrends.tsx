import Link from "next/link";
import { depotName, formatMoneyIndian, formatQtyIndian } from "@/lib/format";
import type { ConsumptionOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { LineChart } from "@/components/ui/charts/LineChart";
import { Heatmap } from "@/components/ui/charts/Heatmap";
import { BarChart } from "@/components/ui/charts/BarChart";
import { SortTh } from "@/components/ui/SortableTable";

const CALENDAR_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function hrefForPage(filters: AnalyticsFilters, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  params.set("page", String(page));
  return `/analytics/consumption?${params.toString()}`;
}

export function ConsumptionTrends({ data, filters, page }: { data: ConsumptionOut; filters: AnalyticsFilters; page: number }) {
  const noData = data.by_family_month.length === 0 && data.movers.total === 0 && data.level_shifts.total === 0;
  const families = [...new Set(data.by_family_month.map((p) => p.family))];
  const months = [...new Set(data.by_family_month.map((p) => p.month))].sort();

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Consumption trends</h1>
          <p className="text-body mt-1">What is being used, where, when, and is it changing.</p>
        </div>
        <ExportCsvButton page="consumption" table="movers" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      {noData ? (
        <div className="card p-10 flex flex-col items-center gap-2 text-center">
          <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
            <AppIcon name="search" className="w-5 h-5 text-muted" />
          </span>
          <p className="font-semibold">No items match these filters</p>
          <Link href="/analytics/consumption" className="btn-secondary mt-2">
            Clear filters
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Issues (12 months)" value={formatMoneyIndian(data.issues_value_12mo)} />
            <StatCard
              label="Growth vs year before"
              value={`${data.growth_pct > 0 ? "+" : ""}${(data.growth_pct * 100).toFixed(0)}%`}
              tone={data.growth_pct > 0 ? "pass" : data.growth_pct < 0 ? "fail" : "neutral"}
            />
            <StatCard label="Seasonal items" value={formatQtyIndian(data.pattern_counts.Seasonal)} subtext={`${formatQtyIndian(data.pattern_counts.Steady)} steady`} />
            <StatCard label="Lumpy items" value={formatQtyIndian(data.pattern_counts.Lumpy)} subtext={`${formatQtyIndian(data.pattern_counts.New)} new`} />
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Monthly issues by family</h2>
            <LineChart
              title="Monthly issues by family"
              series={families.map((f) => ({
                label: f,
                points: months.map((m) => ({ x: m.slice(0, 7), y: data.by_family_month.find((p) => p.family === f && p.month === m)?.qty ?? 0 })),
              }))}
              valueFormat="qty"
            />
          </div>

          <div className="grid grid-cols-[3fr_2fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Seasonality by family</h2>
              <Heatmap
                title="Seasonality index by family and calendar month"
                rows={families}
                cols={CALENDAR_MONTHS}
                cells={data.seasonality.map((s) => ({ row: s.family, col: CALENDAR_MONTHS[s.calendar_month - 1], value: s.index, label: s.index.toFixed(1) }))}
                valueFormat="plain"
              />
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Issues per 100 wagons by depot</h2>
              <BarChart
                title="Issues per 100 wagons by depot"
                data={data.issues_per_100_wagons.map((d) => ({ label: depotName(d.depot_code).replace("Wagon depot ", "WD-"), value: d.value }))}
                valueFormat="plain"
              />
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Biggest movers</h2>
              <ExportCsvButton page="consumption" table="movers" filters={filters} />
            </div>
            {data.movers.rows.length === 0 ? (
              <p className="ts-small text-muted">No items moved significantly in this period.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" />
                    <SortTh label="Depot" sortKey="depot_code" />
                    <SortTh label="Last 6 months" align="right" sortKey="last_6mo" />
                    <SortTh label="Prior 6 months" align="right" sortKey="prior_6mo" />
                    <SortTh label="Change" align="right" sortKey="change_pct" />
                  </tr>
                </thead>
                <tbody>
                  {data.movers.rows.map((r) => (
                    <tr key={`${r.pl_number}|${r.depot_code}`} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href={`/items/${encodeURIComponent(r.pl_number)}/${r.depot_code}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{depotName(r.depot_code)}</td>
                      <td className="py-2.5 px-2 text-right">{formatQtyIndian(r.last_6mo)}</td>
                      <td className="py-2.5 px-2 text-right">{formatQtyIndian(r.prior_6mo)}</td>
                      <td className={`py-2.5 px-2 text-right ${r.change_pct > 0 ? "text-pass" : "text-fail"}`}>
                        {r.change_pct > 0 ? "+" : ""}
                        {(r.change_pct * 100).toFixed(0)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Level shifts detected</h2>
              <ExportCsvButton page="consumption" table="level_shifts" filters={filters} />
            </div>
            {data.level_shifts.rows.length === 0 ? (
              <p className="ts-small text-muted">No level shifts detected in this period.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <th className="py-2 px-2 font-semibold">Item</th>
                    <th className="py-2 px-2 font-semibold">Depot</th>
                    <th className="py-2 px-2 font-semibold text-right">Shift</th>
                    <th className="py-2 px-2 font-semibold">Note</th>
                  </tr>
                </thead>
                <tbody>
                  {data.level_shifts.rows.map((r) => (
                    <tr key={`${r.pl_number}|${r.depot_code}`} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href={`/items/${encodeURIComponent(r.pl_number)}/${r.depot_code}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{depotName(r.depot_code)}</td>
                      <td className={`py-2.5 px-2 text-right ${r.shift_pct > 0 ? "text-pass" : "text-fail"}`}>
                        {r.shift_pct > 0 ? "+" : ""}
                        {(r.shift_pct * 100).toFixed(0)}%
                      </td>
                      <td className="py-2.5 px-2 text-muted">{r.note}</td>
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
            {page * 10 < data.movers.total || page * 10 < data.level_shifts.total ? (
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
