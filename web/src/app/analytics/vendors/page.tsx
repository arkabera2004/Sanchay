import { AppShell } from "@/components/shell/AppShell";
import { VendorPerformance } from "@/screens/sanchay/analytics/VendorPerformance";
import { getVendorsAnalytics } from "@/lib/api";

export default async function VendorsAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{
    depot?: string; family?: string; criticality?: string; months?: string; q?: string; sort?: string; dir?: string; page?: string; page_size?: string;
    single_source_sort?: string; single_source_dir?: string;
  }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getVendorsAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <VendorPerformance data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
