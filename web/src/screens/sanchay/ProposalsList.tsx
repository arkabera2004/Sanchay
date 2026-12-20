import Link from "next/link";
import type { ProposalsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { SegmentedTabs } from "@/components/ui/SegmentedTabs";

const STATUS_TONE: Record<string, "amber" | "pass" | "fail"> = { pending: "amber", approved: "pass", rejected: "fail" };

export function ProposalsList({ data, status }: { data: ProposalsOut; status: string }) {
  const tabs = [
    { key: "all", label: "All", count: data.total },
    { key: "pending", label: "Pending", count: data.rows.filter((r) => r.status === "pending").length },
    { key: "approved", label: "Approved", count: data.rows.filter((r) => r.status === "approved").length },
    { key: "rejected", label: "Rejected", count: data.rows.filter((r) => r.status === "rejected").length },
  ];

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Proposals</h1>
      <SegmentedTabs tabs={tabs} active={status} hrefFor={(key) => `/proposals?status=${key}`} />
      <div className="card overflow-hidden">
        <table className="w-full text-[13px]">
          <thead>
            <tr className="bg-surface text-[11px] uppercase tracking-[0.04em] text-muted text-left">
              <th className="px-4 h-9 font-semibold">Item</th>
              <th className="px-4 h-9 font-semibold">Depot</th>
              <th className="px-4 h-9 font-semibold text-right">Transfer</th>
              <th className="px-4 h-9 font-semibold text-right">Demand</th>
              <th className="px-4 h-9 font-semibold">Status</th>
              <th className="px-4 h-9 font-semibold">Created</th>
            </tr>
          </thead>
          <tbody>
            {data.rows.map((row) => (
              <tr key={row.id} className="border-t border-line hover:bg-surface-2">
                <td className="px-4 py-2.5">
                  <Link href={`/proposals/${row.id}`} className="hover:underline">
                    {row.description}
                  </Link>
                  <div className="text-muted text-[12px]">PL {row.pl_number}</div>
                </td>
                <td className="px-4 py-2.5">{row.depot_code}</td>
                <td className="px-4 py-2.5 text-right">
                  {row.transfer_qty > 0 ? `${row.transfer_qty.toLocaleString("en-IN")} from ${row.transfer_from_depot}` : "-"}
                </td>
                <td className="px-4 py-2.5 text-right">{row.demand_qty > 0 ? row.demand_qty.toLocaleString("en-IN") : "-"}</td>
                <td className="px-4 py-2.5">
                  <Chip tone={STATUS_TONE[row.status] ?? "neutral"}>{row.status}</Chip>
                </td>
                <td className="px-4 py-2.5 text-muted">{row.created_at}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-[12px] text-muted">
        Showing {data.rows.length} of {data.total}
      </p>
    </div>
  );
}
