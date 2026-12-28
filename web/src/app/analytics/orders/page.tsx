import { AppShell } from "@/components/shell/AppShell";
import { OrdersAndDues } from "@/screens/sanchay/analytics/OrdersAndDues";
import { getOrdersAnalytics } from "@/lib/api";

export default async function OrdersAnalyticsPage({
  searchParams,
}: {
  searchParams: Promise<{ depot?: string; family?: string; criticality?: string; months?: string; sort?: string; dir?: string; page?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getOrdersAnalytics({ ...params, page });
  return (
    <AppShell>
      <OrdersAndDues data={data} filters={params} page={page} />
    </AppShell>
  );
}
