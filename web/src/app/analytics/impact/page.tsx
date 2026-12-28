import { AppShell } from "@/components/shell/AppShell";
import { DecisionsAndImpact } from "@/screens/sanchay/analytics/DecisionsAndImpact";
import { getImpactAnalytics } from "@/lib/api";

export default async function ImpactAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; sort?: string; dir?: string; page?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getImpactAnalytics({ ...params, page });
  return (
    <AppShell>
      <DecisionsAndImpact data={data} filters={params} page={page} />
    </AppShell>
  );
}
