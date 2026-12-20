import { AppShell } from "@/components/shell/AppShell";
import { ItemDetail } from "@/screens/sanchay/ItemDetail";
import { getItemDetail } from "@/lib/api";

export default async function ItemDetailPage({
  params,
  searchParams,
}: {
  params: Promise<{ pl: string; depot: string }>;
  searchParams: Promise<{ state?: string }>;
}) {
  const { pl, depot } = await params;
  const { state } = await searchParams;
  const data = await getItemDetail(pl, depot, { state });
  return (
    <AppShell>
      <ItemDetail data={data} />
    </AppShell>
  );
}
