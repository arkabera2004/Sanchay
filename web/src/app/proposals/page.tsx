import { AppShell } from "@/components/shell/AppShell";
import { ProposalsList } from "@/screens/sanchay/ProposalsList";
import { getProposals, type ProposalListRow } from "@/lib/api";

// sanchay_proposal.status is literally the decision string written by
// decide_proposal() - "pending" | "approve" | "change" | "reject" (never
// "approved"/"rejected"); "approve" and "change" both read as an approved
// outcome to the officer, so the "Approved" tab merges both.
export default async function ProposalsPage({ searchParams }: { searchParams: Promise<{ status?: string; depot?: string; page?: string }> }) {
  const { status, depot, page: pageParam } = await searchParams;
  const tab = status ?? "all";
  // "approved"/"all" merge multiple real statuses into one virtual
  // list, so only the single real statuses (pending/rejected) support
  // real pagination - each gets its own page number from the URL.
  const page = Number(pageParam ?? "1") || 1;
  const [pending, approve, change, reject] = await Promise.all([
    getProposals({ status: "pending", depot, page_size: 50, page: tab === "pending" ? page : 1 }),
    getProposals({ status: "approve", depot, page_size: 50 }),
    getProposals({ status: "change", depot, page_size: 50 }),
    getProposals({ status: "reject", depot, page_size: 50, page: tab === "rejected" ? page : 1 }),
  ]);

  const byRows = (rows: ProposalListRow[], total: number) => ({ total, page: 1, page_size: 50, rows });
  const approved = byRows([...approve.rows, ...change.rows].sort((a, b) => b.id - a.id), approve.total + change.total);
  const all = byRows(
    [...pending.rows, ...approved.rows, ...reject.rows].sort((a, b) => b.id - a.id),
    pending.total + approved.total + reject.total,
  );

  const data = tab === "pending" ? pending : tab === "approved" ? approved : tab === "rejected" ? reject : all;

  return (
    <AppShell>
      <ProposalsList
        data={data}
        status={tab}
        depot={depot}
        statusCounts={{ pending: pending.total, approved: approved.total, rejected: reject.total }}
      />
    </AppShell>
  );
}
