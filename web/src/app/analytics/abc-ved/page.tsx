import { AppShell } from "@/components/shell/AppShell";
import { AbcVed } from "@/screens/sanchay/analytics/AbcVed";
import { getAbcVedAnalytics } from "@/lib/api";

export default async function AbcVedAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; q?: string; sort?: string; dir?: string; cell?: string; page?: string; page_size?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getAbcVedAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <AbcVed data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
