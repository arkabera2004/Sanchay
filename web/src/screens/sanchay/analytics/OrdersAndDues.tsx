import Link from "next/link";
import { depotName, formatMoneyIndian, formatShortDate } from "@/lib/format";
import type { OrdersOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { BarChart } from "@/components/ui/charts/BarChart";
import { SortTh } from "@/components/ui/SortableTable";

function hrefForPage(filters: AnalyticsFilters, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  params.set("page", String(page));
  return `/analytics/orders?${params.toString()}`;
}

export function OrdersAndDues({ data, filters, page }: { data: OrdersOut; filters: AnalyticsFilters; page: number }) {
  const noData = data.open_orders.count === 0 && data.at_risk.total === 0;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Orders and dues</h1>
          <p className="text-body mt-1">What is on order, what is overdue, and will it land in time.</p>
        </div>
        <ExportCsvButton page="orders" table="at_risk" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      {noData ? (
        <div className="card p-10 flex flex-col items-center gap-2 text-center">
          <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
            <AppIcon name="search" className="w-5 h-5 text-muted" />
          </span>
          <p className="font-semibold">No items match these filters</p>
          <Link href="/analytics/orders" className="btn-secondary mt-2">
            Clear filters
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Open orders" value={String(data.open_orders.count)} subtext={formatMoneyIndian(data.open_orders.value)} />
            <StatCard label="Overdue" value={String(data.overdue.count)} subtext={formatMoneyIndian(data.overdue.value)} tone={data.overdue.count > 0 ? "fail" : "pass"} />
            <StatCard label="Value overdue" value={formatMoneyIndian(data.overdue.value)} tone={data.overdue.value > 0 ? "fail" : "pass"} />
            <StatCard label="Lands after stockout" value={String(data.lands_after_stockout_count)} tone={data.lands_after_stockout_count > 0 ? "fail" : "pass"} />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Ageing (overdue only)</h2>
              <BarChart title="Overdue value by ageing bucket" data={data.ageing.map((b) => ({ label: b.bucket, value: b.value }))} valueFormat="money" />
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Value due, next 6 months</h2>
              <BarChart title="Value due by month" data={data.value_due_by_month.map((m) => ({ label: m.month.slice(5), value: m.value }))} valueFormat="money" />
            </div>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Proposals funnel</h2>
            <div className="flex items-center gap-6">
              <div className="flex flex-col items-center gap-1">
                <span className="ts-title text-ink">{data.funnel.drafted}</span>
                <span className="ts-small text-muted">Drafted</span>
              </div>
              <AppIcon name="chevron-right" className="text-muted" />
              <div className="flex flex-col items-center gap-1">
                <span className="ts-title text-ink">{data.funnel.approved}</span>
                <span className="ts-small text-muted">Approved</span>
              </div>
              <AppIcon name="chevron-right" className="text-muted" />
              <div className="flex flex-col items-center gap-1">
                <span className="ts-title text-ink">{data.funnel.demand_raised}</span>
                <span className="ts-small text-muted">Demand raised</span>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">At-risk dues</h2>
              <ExportCsvButton page="orders" table="at_risk" filters={filters} />
            </div>
            {data.at_risk.rows.length === 0 ? (
              <p className="ts-small text-muted">No at-risk dues match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="PO" sortKey="po_no" />
                    <SortTh label="Item" sortKey="description" />
                    <SortTh label="Depot" sortKey="depot_code" />
                    <SortTh label="Vendor" sortKey="vendor_name" />
                    <SortTh label="Due" sortKey="due_on" />
                    <SortTh label="Days late" align="right" sortKey="days_late" />
                    <SortTh label="Cover left" align="right" sortKey="days_of_cover" />
                    <SortTh label="Gap days" align="right" sortKey="gap_days" />
                    <th className="py-2 px-2 font-semibold"></th>
                  </tr>
                </thead>
                <tbody>
                  {data.at_risk.rows.map((r) => (
                    <tr key={r.po_no} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2 font-medium">{r.po_no}</td>
                      <td className="py-2.5 px-2">
                        <Link href={`/items/${encodeURIComponent(r.pl_number)}/${r.depot_code}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{depotName(r.depot_code)}</td>
                      <td className="py-2.5 px-2 text-muted">{r.vendor_name}</td>
                      <td className="py-2.5 px-2">{formatShortDate(r.due_on)}</td>
                      <td className={`py-2.5 px-2 text-right ${r.days_late > 0 ? "text-fail" : "text-muted"}`}>{r.days_late > 0 ? r.days_late : "-"}</td>
                      <td className="py-2.5 px-2 text-right">{r.days_of_cover != null ? r.days_of_cover.toFixed(0) : "-"}</td>
                      <td className={`py-2.5 px-2 text-right ${r.gap_days != null && r.gap_days > 0 ? "text-fail" : "text-muted"}`}>
                        {r.gap_days != null ? r.gap_days.toFixed(0) : "-"}
                      </td>
                      <td className="py-2.5 px-2 text-right">
                        {r.proposal_id ? (
                          <Link href={`/proposals/${r.proposal_id}`} className="text-action ts-small">
                            Open
                          </Link>
                        ) : null}
                      </td>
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
            {page * 10 < data.at_risk.total ? (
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
