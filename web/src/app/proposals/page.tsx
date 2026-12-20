import { AppShell } from "@/components/shell/AppShell";
import { ProposalsList } from "@/screens/sanchay/ProposalsList";
import { getProposals } from "@/lib/api";

export default async function ProposalsPage({ searchParams }: { searchParams: Promise<{ status?: string }> }) {
  const { status } = await searchParams;
  const data = await getProposals({ status: status && status !== "all" ? status : undefined, page_size: 50 });
  return (
    <AppShell>
      <ProposalsList data={data} status={status ?? "all"} />
    </AppShell>
  );
}
