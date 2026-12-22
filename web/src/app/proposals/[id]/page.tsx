import Link from "next/link";
import { AppShell } from "@/components/shell/AppShell";
import { ProposalReview } from "@/screens/sanchay/ProposalReview";
import { getProposal } from "@/lib/api";

export default async function ProposalDetailPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ state?: string }>;
}) {
  const { id } = await params;
  const { state } = await searchParams;
  const proposal = await getProposal(Number(id), { state });
  return (
    <AppShell
      breadcrumb={
        <>
          <Link href="/proposals" className="text-muted hover:underline">
            Proposals
          </Link>
          <span className="text-muted">/</span>
          <span className="font-medium">PR-{String(proposal.id).padStart(4, "0")}</span>
        </>
      }
    >
      <ProposalReview proposal={proposal} previewState={state} />
    </AppShell>
  );
}
