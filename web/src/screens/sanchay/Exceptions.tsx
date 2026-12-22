import Link from "next/link";
import type { ExceptionsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { SegmentedTabs } from "@/components/ui/SegmentedTabs";
import { Banner } from "@/components/ui/Banner";
import { depotName, formatShortDate } from "@/lib/format";
import { TableKeyNav } from "@/components/ui/TableKeyNav";

function daysTone(days: number): "fail" | "amber" | undefined {
  if (days < 30) return "fail";
  if (days < 60) return "amber";
  return undefined;
}

export function Exceptions({ data, tab }: { data: ExceptionsOut; tab: string }) {
  if (data.total === 0) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="ts-title">Exceptions</h1>
        <Banner tone="pass" title="All clear - nothing is below its reorder point right now">
          The next check runs tonight at 02:10.
        </Banner>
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

      <SegmentedTabs tabs={tabs} active={tab} hrefFor={(key) => `/exceptions?tab=${key}`} />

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
            {data.rows.map((row) => {
              const tone = daysTone(row.days_left);
              return (
                <tr
                  key={`${row.pl_number}|${row.depot_code}`}
                  data-row-href={row.proposal_id ? `/proposals/${row.proposal_id}` : undefined}
                  className="border-t border-line hover:bg-surface-2"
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
                      <Link href={`/proposals/${row.proposal_id}`} className="btn-secondary inline-block">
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

      <p className="ts-small text-muted">
        Showing {data.rows.length} of {data.total}
      </p>
    </div>
  );
}
