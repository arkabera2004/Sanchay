import { AppShell } from "@/components/shell/AppShell";
import { InventoryHealth } from "@/screens/sanchay/analytics/InventoryHealth";
import { getInventoryAnalytics } from "@/lib/api";

export default async function InventoryAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; page?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getInventoryAnalytics({ ...params, page });
  return (
    <AppShell>
      <InventoryHealth data={data} filters={params} page={page} />
    </AppShell>
  );
}
