import { AppShell } from "@/components/shell/AppShell";
import { DecisionsAndImpact } from "@/screens/sanchay/analytics/DecisionsAndImpact";
import { getImpactAnalytics } from "@/lib/api";

export default async function ImpactAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{
    depot?: string; family?: string; criticality?: string; months?: string; q?: string; sort?: string; dir?: string; page?: string; page_size?: string;
    pattern_sort?: string; pattern_dir?: string;
  }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getImpactAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <DecisionsAndImpact data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
