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
  // `pl` arrives from the URL still percent-encoded (the space in "3010
  // 2217" is encoded by every link into this route) - decode once here so
  // getItemDetail's own encodeURIComponent doesn't double-encode it.
  const data = await getItemDetail(decodeURIComponent(pl), decodeURIComponent(depot), { state });
  return (
    <AppShell>
      <ItemDetail data={data} />
    </AppShell>
  );
}
