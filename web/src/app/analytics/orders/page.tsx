import { AppShell } from "@/components/shell/AppShell";
import { OrdersAndDues } from "@/screens/sanchay/analytics/OrdersAndDues";
import { getOrdersAnalytics } from "@/lib/api";

export default async function OrdersAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; q?: string; sort?: string; dir?: string; page?: string; page_size?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const pageSize = Number(params.page_size ?? "10") || 10;
  const data = await getOrdersAnalytics({ ...params, page, page_size: String(pageSize) });
  return (
    <AppShell>
      <OrdersAndDues data={data} filters={params} page={page} pageSize={pageSize} />
    </AppShell>
  );
}
