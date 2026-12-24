import Link from "next/link";
import type { ExceptionsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { SegmentedTabs } from "@/components/ui/SegmentedTabs";
import { depotName, formatShortDate } from "@/lib/format";
import { TableKeyNav } from "@/components/ui/TableKeyNav";
import { ExceptionsDepotFilter } from "@/components/sanchay/ExceptionsDepotFilter";
import { AppIcon } from "@/components/ui/icons";

function formatCheckedAt(iso: string | null): string {
  if (!iso) return "Checked overnight";
  const today = new Date().toISOString().slice(0, 10);
  const day = iso.slice(0, 10) === today ? "today" : new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
  return `Checked ${day} ${iso.slice(11, 16)}`;
}

function daysTone(days: number): "fail" | "amber" | undefined {
  if (days < 30) return "fail";
  if (days < 60) return "amber";
  return undefined;
}

export function Exceptions({ data, tab, depot }: { data: ExceptionsOut; tab: string; depot?: string }) {
  if (data.total === 0) {
    return (
      <div className="flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <h1 className="ts-title">Exceptions</h1>
          <Chip tone="pass">{formatCheckedAt(data.checked_at)}</Chip>
        </div>
        <p className="text-body -mt-2">Nothing is below its reorder point today.</p>

        <div className="card p-10 flex flex-col items-center text-center gap-2">
          <span className="w-14 h-14 rounded-full bg-pass-bg flex items-center justify-center">
            <AppIcon name="check" className="w-6 h-6 text-pass" />
          </span>
          <h2 className="ts-section font-semibold mt-2">All {data.items_checked.toLocaleString("en-IN")} items have enough cover</h2>
          <p className="text-muted max-w-md">
            The next check runs tomorrow at 02:10. An item appears here the day it drops below its reorder point.
          </p>
          <div className="flex gap-2 mt-3">
            <Link href="/items?sort=cover" className="btn-secondary">
              See items closest to reorder
            </Link>
            <Link href="/audit" className="text-action ts-body font-medium flex items-center px-2">
              Past exceptions
            </Link>
          </div>
        </div>

        {data.closest_to_reorder.length > 0 ? (
          <div>
            <h2 className="ts-section font-semibold mb-3">Closest to reorder point</h2>
            <div className="card divide-y divide-line">
              {data.closest_to_reorder.map((row) => (
                <Link
                  key={`${row.pl_number}|${row.depot_code}`}
                  href={`/items/${encodeURIComponent(row.pl_number)}/${row.depot_code}`}
                  className="flex items-center gap-4 p-4 hover:bg-surface-2"
                >
                  <div className="w-14 shrink-0 flex flex-col items-start">
                    <span className="font-semibold ts-section">{row.days_of_cover.toFixed(0)}</span>
                    <span className="ts-table-header text-muted">days</span>
                  </div>
                  <div className="flex-1">
                    <div className="font-medium">
                      {row.description} <span className="text-muted ts-small font-normal">{depotName(row.depot_code)}</span>
                    </div>
                    <div className="text-muted ts-small">
                      Reorder point is reached in about {row.days_until_reorder.toFixed(0)} days.
                    </div>
                  </div>
                  <span className="text-action ts-body font-medium shrink-0">Open item</span>
                </Link>
              ))}
            </div>
          </div>
        ) : null}
      </div>
    );
  }

  const tabs = [
    { key: "all", label: "All", count: data.total },
    { key: "safety", label: "Safety", count: data.summary.safety },
    { key: "transfer_possible", label: "Transfer possible", count: data.summary.transfer_possible },
    { key: "waiting_on_order", label: "Waiting on order", count: data.summary.waiting_on_order },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="ts-title">Exceptions</h1>
        <p className="text-body mt-1">
          {data.total} items are below their reorder point. Sorted by days of cover left.
        </p>
      </div>

      <div className="flex gap-2">
        <Chip tone="fail">{data.summary.under_30_days} under 30 days</Chip>
        <Chip tone="fail">{data.summary.safety} safety items</Chip>
        <Chip tone="pass">{data.summary.transfer_possible} transfer possible</Chip>
        <Chip tone="amber">{data.summary.low_confidence} low confidence</Chip>
      </div>

      <div className="flex items-center justify-between">
        <SegmentedTabs tabs={tabs} active={tab} hrefFor={(key) => `/exceptions?tab=${key}${depot ? `&depot=${depot}` : ""}`} />
        <ExceptionsDepotFilter />
      </div>

      <TableKeyNav containerId="exceptions-table" />
      <div className="card overflow-hidden" id="exceptions-table">
        <table className="w-full ts-body">
          <thead>
            <tr className="bg-surface ts-table-header text-muted text-left">
              <th className="px-4 h-9 font-semibold">Days left</th>
              <th className="px-4 h-9 font-semibold">Item</th>
              <th className="px-4 h-9 font-semibold">Depot</th>
              <th className="px-4 h-9 font-semibold text-right">On hand</th>
              <th className="px-4 h-9 font-semibold text-right">Reorder point</th>
              <th className="px-4 h-9 font-semibold text-right">Forecast/month</th>
              <th className="px-4 h-9 font-semibold">Open order</th>
              <th className="px-4 h-9 font-semibold">Why</th>
              <th className="px-4 h-9 font-semibold" />
            </tr>
          </thead>
          <tbody>
            {data.rows.map((row, i) => {
              const tone = daysTone(row.days_left);
              const isFirst = data.page === 1 && i === 0;
              return (
                <tr
                  key={`${row.pl_number}|${row.depot_code}`}
                  data-row-href={row.proposal_id ? `/proposals/${row.proposal_id}` : undefined}
                  className={`border-t border-line ${isFirst ? "bg-amber-bg/40" : "hover:bg-surface-2"}`}
                >
                  <td className="px-4 py-2.5">
                    <span className={`font-semibold ${tone === "fail" ? "text-fail" : tone === "amber" ? "text-amber" : "text-ink"}`}>
                      {row.days_left.toFixed(0)}
                    </span>
                    <span className="ts-table-header text-muted ml-1">days</span>
                  </td>
                  <td className="px-4 py-2.5">
                    {row.description}
                    <div className="text-muted ts-small">PL {row.pl_number}</div>
                  </td>
                  <td className="px-4 py-2.5">{depotName(row.depot_code)}</td>
                  <td className="px-4 py-2.5 text-right">{row.on_hand.toLocaleString("en-IN")}</td>
                  <td className="px-4 py-2.5 text-right">{row.reorder_point.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</td>
                  <td className="px-4 py-2.5 text-right">{row.forecast_next_month.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</td>
                  <td className="px-4 py-2.5">
                    {row.open_order_date ? (
                      <div>
                        <div>{formatShortDate(row.open_order_date)}</div>
                        <Chip tone={row.open_order_status === "late" ? "fail" : "pass"}>
                          {row.open_order_status === "late" ? `${row.open_order_late_days} days late` : "On time"}
                        </Chip>
                      </div>
                    ) : (
                      <span className="text-muted">None</span>
                    )}
                  </td>
                  <td className="px-4 py-2.5 text-body">{row.why}</td>
                  <td className="px-4 py-2.5 text-right">
                    {row.proposal_id ? (
                      <Link href={`/proposals/${row.proposal_id}`} className={`inline-block ${isFirst ? "btn-primary" : "btn-secondary"}`}>
                        Review
                      </Link>
                    ) : null}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between ts-small text-muted">
        <span>
          Showing page {data.page} of {Math.max(1, Math.ceil(data.total / data.page_size))}
        </span>
        <div className="flex gap-2">
          {data.page > 1 ? (
            <Link className="btn-secondary" href={hrefForPage(tab, depot, data.page - 1)}>
              Previous
            </Link>
          ) : null}
          {data.page * data.page_size < data.total ? (
            <Link className="btn-secondary" href={hrefForPage(tab, depot, data.page + 1)}>
              Next
            </Link>
          ) : null}
        </div>
      </div>
    </div>
  );
}

function hrefForPage(tab: string, depot: string | undefined, page: number): string {
  const params = new URLSearchParams();
  params.set("tab", tab);
  if (depot) params.set("depot", depot);
  params.set("page", String(page));
  return `/exceptions?${params.toString()}`;
}
