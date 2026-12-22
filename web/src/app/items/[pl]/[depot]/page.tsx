import { AppShell } from "@/components/shell/AppShell";
import { ItemDetail } from "@/screens/sanchay/ItemDetail";
import { getItemDetail, getAudit } from "@/lib/api";

export default async function ItemDetailPage({
  params,
  searchParams,
}: {
  params: Promise<{ pl: string; depot: string }>;
  searchParams: Promise<{ state?: string; tab?: string }>;
}) {
  const { pl, depot } = await params;
  const { state, tab } = await searchParams;
  // `pl` arrives from the URL still percent-encoded (the space in "3010
  // 2217" is encoded by every link into this route) - decode once here so
  // getItemDetail's own encodeURIComponent doesn't double-encode it.
  const decodedPl = decodeURIComponent(pl);
  const decodedDepot = decodeURIComponent(depot);
  const data = await getItemDetail(decodedPl, decodedDepot, { state });
  const history = await getAudit({ entity_type: "forecast", entity_id: `${decodedPl}/${decodedDepot}` });
  return (
    <AppShell>
      <ItemDetail data={data} history={history} tab={tab ?? "forecast"} />
    </AppShell>
  );
}
