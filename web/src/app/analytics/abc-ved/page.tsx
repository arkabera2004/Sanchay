import { AppShell } from "@/components/shell/AppShell";
import { AbcVed } from "@/screens/sanchay/analytics/AbcVed";
import { getAbcVedAnalytics } from "@/lib/api";

export default async function AbcVedAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; sort?: string; dir?: string; cell?: string; page?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getAbcVedAnalytics({ ...params, page });
  return (
    <AppShell>
      <AbcVed data={data} filters={params} page={page} />
    </AppShell>
  );
}
