import { StubPage } from "@/components/shell/StubPage";

export default async function ItemDetailPage({
  params,
}: {
  params: Promise<{ pl: string; depot: string }>;
}) {
  const { pl, depot } = await params;
  return (
    <StubPage
      title={`${pl} @ ${depot}`}
      note="Full item card (profile, forecast, policy, cover, proposal, sources) lands here in Phase 9."
    />
  );
}
