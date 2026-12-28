import Link from "next/link";
import { depotName, formatShortDate } from "@/lib/format";
import type { ProposalsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { SegmentedTabs } from "@/components/ui/SegmentedTabs";
import { TableKeyNav } from "@/components/ui/TableKeyNav";
import { ProposalsDepotFilter } from "@/components/sanchay/ProposalsDepotFilter";
import { proposalStatusLabel, proposalStatusTone } from "@/lib/proposalStatus";

export function ProposalsList({
  data,
  status,
  depot,
  statusCounts,
}: {
  data: ProposalsOut;
  status: string;
  depot?: string;
  statusCounts: { pending: number; approved: number; rejected: number };
}) {
  const tabs = [
    { key: "all", label: "All", count: statusCounts.pending + statusCounts.approved + statusCounts.rejected },
    { key: "pending", label: "Pending", count: statusCounts.pending },
    { key: "approved", label: "Approved", count: statusCounts.approved },
    { key: "rejected", label: "Rejected", count: statusCounts.rejected },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h1 className="ts-title">Proposals</h1>
        <ProposalsDepotFilter />
      </div>
      <SegmentedTabs tabs={tabs} active={status} hrefFor={(key) => `/proposals?status=${key}${depot ? `&depot=${depot}` : ""}`} />
      <TableKeyNav containerId="proposals-table" />
      <div className="card overflow-hidden" id="proposals-table">
        <table className="w-full ts-body">
          <thead>
            <tr className="bg-surface ts-table-header text-muted text-left">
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
              <tr key={row.id} data-row-href={`/proposals/${row.id}`} className="border-t border-line hover:bg-surface-2">
                <td className="px-4 py-2.5">
                  <Link href={`/proposals/${row.id}`} className="hover:underline">
                    {row.description}
                  </Link>
                  <div className="text-muted ts-small">PL {row.pl_number}</div>
                </td>
                <td className="px-4 py-2.5">{depotName(row.depot_code)}</td>
                <td className="px-4 py-2.5 text-right">
                  {row.transfer_qty > 0 ? `${row.transfer_qty.toLocaleString("en-IN")} from ${depotName(row.transfer_from_depot)}` : "-"}
                </td>
                <td className="px-4 py-2.5 text-right">{row.demand_qty > 0 ? row.demand_qty.toLocaleString("en-IN") : "-"}</td>
                <td className="px-4 py-2.5">
                  <Chip tone={proposalStatusTone(row.status)}>{proposalStatusLabel(row.status)}</Chip>
                </td>
                <td className="px-4 py-2.5 text-muted">{formatShortDate(row.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex items-center justify-between ts-small text-muted">
        <span>
          Showing page {data.page} of {Math.max(1, Math.ceil(data.total / data.page_size))}
        </span>
        {status === "pending" || status === "rejected" ? (
          <div className="flex gap-2">
            {data.page > 1 ? (
              <Link className="btn-secondary" href={`/proposals?status=${status}${depot ? `&depot=${depot}` : ""}&page=${data.page - 1}`}>
                Previous
              </Link>
            ) : null}
            {data.page * data.page_size < data.total ? (
              <Link className="btn-secondary" href={`/proposals?status=${status}${depot ? `&depot=${depot}` : ""}&page=${data.page + 1}`}>
                Next
              </Link>
            ) : null}
          </div>
        ) : null}
      </div>
    </div>
  );
}
