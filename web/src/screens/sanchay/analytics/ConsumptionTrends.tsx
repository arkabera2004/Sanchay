import Link from "next/link";
import { depotName, formatMoneyIndian, formatQtyIndian } from "@/lib/format";
import type { ConsumptionOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { IssuesPerMonthSection } from "@/components/sanchay/IssuesPerMonthSection";
import { Heatmap } from "@/components/ui/charts/Heatmap";
import { BarChart } from "@/components/ui/charts/BarChart";
import { SortTh } from "@/components/ui/SortableTable";
import { Pagination } from "@/components/ui/Pagination";

const CALENDAR_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function hrefForPage(filters: AnalyticsFilters, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.q) params.set("q", filters.q);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  if (filters.level_shift_sort) params.set("level_shift_sort", filters.level_shift_sort);
  if (filters.level_shift_dir) params.set("level_shift_dir", filters.level_shift_dir);
  params.set("page", String(page));
  return `/analytics/consumption?${params.toString()}`;
}

export function ConsumptionTrends({
  data,
  filters,
  page,
  pageSize,
}: {
  data: ConsumptionOut;
  filters: AnalyticsFilters;
  page: number;
  pageSize: number;
}) {
  const noData = data.by_family_month.length === 0 && data.movers.total === 0 && data.level_shifts.total === 0;
  const families = [...new Set(data.by_family_month.map((p) => p.family))];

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

          <IssuesPerMonthSection byFamilyMonth={data.by_family_month} familiesSummary={data.families_summary} />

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

          <Pagination total={data.movers.total} page={page} pageSize={pageSize} hrefForPage={(p) => hrefForPage(filters, p)} />

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Level shifts detected</h2>
              <ExportCsvButton page="consumption" table="level_shifts" filters={filters} sortParamPrefix="level_shift" />
            </div>
            {data.level_shifts.rows.length === 0 ? (
              <p className="ts-small text-muted">No level shifts detected in this period.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" paramPrefix="level_shift" />
                    <SortTh label="Depot" sortKey="depot_code" paramPrefix="level_shift" />
                    <SortTh label="Shift" align="right" sortKey="shift_pct" paramPrefix="level_shift" />
                    <SortTh label="Note" sortKey="note" paramPrefix="level_shift" />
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

          <Pagination total={data.level_shifts.total} page={page} pageSize={pageSize} hrefForPage={(p) => hrefForPage(filters, p)} />
        </>
      )}
    </div>
  );
}
