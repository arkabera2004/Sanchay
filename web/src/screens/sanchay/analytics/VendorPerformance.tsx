import Link from "next/link";
import { formatMoneyIndian } from "@/lib/format";
import type { VendorsOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { Chip } from "@/components/ui/Chip";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { LineChart } from "@/components/ui/charts/LineChart";
import { BarChart } from "@/components/ui/charts/BarChart";
import { SortTh } from "@/components/ui/SortableTable";
import { Pagination } from "@/components/ui/Pagination";

function bandTone(band: string): "pass" | "amber" | "fail" {
  if (band === "Good") return "pass";
  if (band === "Watch") return "amber";
  return "fail";
}

function hrefForPage(filters: AnalyticsFilters & { single_source_sort?: string; single_source_dir?: string }, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.q) params.set("q", filters.q);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  if (filters.single_source_sort) params.set("single_source_sort", filters.single_source_sort);
  if (filters.single_source_dir) params.set("single_source_dir", filters.single_source_dir);
  params.set("page", String(page));
  return `/analytics/vendors?${params.toString()}`;
}

export function VendorPerformance({
  data,
  filters,
  page,
  pageSize,
}: {
  data: VendorsOut;
  filters: AnalyticsFilters & { single_source_sort?: string; single_source_dir?: string };
  page: number;
  pageSize: number;
}) {
  const noData = data.scorecard.total === 0 && data.single_source.total === 0;
  const avgPromised = data.promised_vs_actual.length
    ? data.promised_vs_actual.reduce((s, p) => s + p.promised_days, 0) / data.promised_vs_actual.length
    : 0;
  const avgActual = data.promised_vs_actual.length
    ? data.promised_vs_actual.reduce((s, p) => s + p.actual_days, 0) / data.promised_vs_actual.length
    : 0;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Vendor performance</h1>
          <p className="text-body mt-1">Which vendors deliver late, and how late.</p>
        </div>
        <ExportCsvButton page="vendors" table="scorecard" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      {noData ? (
        <div className="card p-10 flex flex-col items-center gap-2 text-center">
          <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
            <AppIcon name="search" className="w-5 h-5 text-muted" />
          </span>
          <p className="font-semibold">No items match these filters</p>
          <Link href="/analytics/vendors" className="btn-secondary mt-2">
            Clear filters
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Delivered within 15 days of promise" value={`${(data.delivered_within_window_pct * 100).toFixed(0)}%`} />
            <StatCard label="Average delay" value={`${data.avg_delay_days.toFixed(0)}d`} />
            <StatCard label="Average real lead time" value={`${data.avg_real_lead_time_days.toFixed(0)}d`} />
            <StatCard label="Unreliable vendor share" value={`${(data.unreliable_share * 100).toFixed(0)}%`} tone={data.unreliable_share > 0 ? "fail" : "pass"} />
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Vendor scorecard</h2>
              <ExportCsvButton page="vendors" table="scorecard" filters={filters} />
            </div>
            {data.scorecard.rows.length === 0 ? (
              <p className="ts-small text-muted">No vendors match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Vendor" sortKey="vendor_name" />
                    <SortTh label="Group" sortKey="vendor_group" />
                    <SortTh label="Orders" align="right" sortKey="orders_count" />
                    <SortTh label="Value" align="right" sortKey="value" />
                    <SortTh label="Delivered within 15d" align="right" sortKey="delivered_within_window_pct" />
                    <SortTh label="Avg delay" align="right" sortKey="avg_delay_days" />
                    <SortTh label="Band" sortKey="band" />
                    <SortTh label="Trend" align="right" sortKey="trend_pct" />
                  </tr>
                </thead>
                <tbody>
                  {data.scorecard.rows.map((r) => (
                    <tr key={r.vendor_name} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2 font-medium">{r.vendor_name}</td>
                      <td className="py-2.5 px-2 text-muted">{r.vendor_group}</td>
                      <td className="py-2.5 px-2 text-right">{r.orders_count}</td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.value)}</td>
                      <td className="py-2.5 px-2 text-right">{(r.delivered_within_window_pct * 100).toFixed(0)}%</td>
                      <td className="py-2.5 px-2 text-right">{r.avg_delay_days.toFixed(0)}d</td>
                      <td className="py-2.5 px-2">
                        <Chip tone={bandTone(r.band)}>{r.band}</Chip>
                      </td>
                      <td className={`py-2.5 px-2 text-right ${r.trend_pct > 0 ? "text-pass" : r.trend_pct < 0 ? "text-fail" : "text-muted"}`}>
                        {r.trend_pct > 0 ? "+" : ""}
                        {(r.trend_pct * 100).toFixed(0)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <Pagination total={data.scorecard.total} page={page} pageSize={pageSize} hrefForPage={(p) => hrefForPage(filters, p)} />

          <div className="grid grid-cols-2 gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Promised vs actual lead time (average)</h2>
              <BarChart
                title="Promised vs actual lead time, average days"
                data={[
                  { label: "Promised", value: avgPromised },
                  { label: "Actual", value: avgActual },
                ]}
                valueFormat="plain"
              />
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Delivered within 15 days, by quarter</h2>
              <LineChart
                title="Delivered within 15 days of promise, by quarter"
                series={[{ label: "Delivered within 15d", points: data.on_time_by_quarter.map((q) => ({ x: q.quarter, y: q.delivered_within_window_pct })) }]}
                valueFormat="percent"
              />
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Single-source items</h2>
              <ExportCsvButton page="vendors" table="single_source" filters={filters} sortParamPrefix="single_source" />
            </div>
            {data.single_source.rows.length === 0 ? (
              <p className="ts-small text-muted">No single-source items match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" paramPrefix="single_source" />
                    <SortTh label="Vendor group" sortKey="vendor_group" paramPrefix="single_source" />
                    <SortTh label="Sole vendor" sortKey="vendor_name" paramPrefix="single_source" />
                  </tr>
                </thead>
                <tbody>
                  {data.single_source.rows.map((r) => (
                    <tr key={r.pl_number} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href={`/items?q=${encodeURIComponent(r.pl_number)}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2 text-muted">{r.vendor_group}</td>
                      <td className="py-2.5 px-2">{r.vendor_name}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <Pagination total={data.single_source.total} page={page} pageSize={pageSize} hrefForPage={(p) => hrefForPage(filters, p)} />
        </>
      )}
    </div>
  );
}
