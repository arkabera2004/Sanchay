import { AppShell } from "@/components/shell/AppShell";
import { VendorPerformance } from "@/screens/sanchay/analytics/VendorPerformance";
import { getVendorsAnalytics } from "@/lib/api";

export default async function VendorsAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; sort?: string; dir?: string; page?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getVendorsAnalytics({ ...params, page });
  return (
    <AppShell>
      <VendorPerformance data={data} filters={params} page={page} />
    </AppShell>
  );
}
