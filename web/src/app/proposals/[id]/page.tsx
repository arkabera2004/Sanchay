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
    <AppShell>
      <ProposalReview proposal={proposal} />
    </AppShell>
  );
}
