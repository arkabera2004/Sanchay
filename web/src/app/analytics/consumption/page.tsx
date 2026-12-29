import { AppShell } from "@/components/shell/AppShell";
import { ConsumptionTrends } from "@/screens/sanchay/analytics/ConsumptionTrends";
import { getConsumptionAnalytics } from "@/lib/api";

export default async function ConsumptionAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{
    depot?: string; family?: string; criticality?: string; months?: string; q?: string; sort?: string; dir?: string; page?: string; page_size?: string;
    level_shift_sort?: string; level_shift_dir?: string;
  }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getConsumptionAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <ConsumptionTrends data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
