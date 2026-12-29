import { AppShell } from "@/components/shell/AppShell";
import { InventoryHealth } from "@/screens/sanchay/analytics/InventoryHealth";
import { getInventoryAnalytics } from "@/lib/api";

export default async function InventoryAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{
    depot?: string; family?: string; criticality?: string; months?: string; q?: string; page?: string; page_size?: string;
    sort?: string; dir?: string; non_moving_sort?: string; non_moving_dir?: string;
  }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getInventoryAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <InventoryHealth data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
