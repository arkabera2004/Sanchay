import { AppShell } from "@/components/shell/AppShell";
import { ProposalsList } from "@/screens/sanchay/ProposalsList";
import { getProposals, type ProposalListRow } from "@/lib/api";

// sanchay_proposal.status is literally the decision string written by
// decide_proposal() - "pending" | "approve" | "change" | "reject" (never
// "approved"/"rejected"); "approve" and "change" both read as an approved
// outcome to the officer, so the "Approved" tab merges both.
export default async function ProposalsPage({ searchParams }: { searchParams: Promise<{ status?: string }> }) {
  const { status } = await searchParams;
  const tab = status ?? "all";
  const [pending, approve, change, reject] = await Promise.all([
    getProposals({ status: "pending", page_size: 50 }),
    getProposals({ status: "approve", page_size: 50 }),
    getProposals({ status: "change", page_size: 50 }),
    getProposals({ status: "reject", page_size: 50 }),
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
        statusCounts={{ pending: pending.total, approved: approved.total, rejected: reject.total }}
      />
    </AppShell>
  );
}
