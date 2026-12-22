import { AppShell } from "@/components/shell/AppShell";
import { Items } from "@/screens/sanchay/Items";
import { getItems } from "@/lib/api";

export default async function ItemsPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string; q?: string; depot?: string; pattern?: string; criticality?: string; sort?: string; state?: string }>;
}) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getItems({
    page,
    q: params.q,
    depot: params.depot,
    pattern: params.pattern,
    criticality: params.criticality,
    sort: params.sort,
    state: params.state,
  });
  return (
    <AppShell>
      <Items
        data={data}
        query={{ page, page_size: data.page_size, q: params.q, depot: params.depot, pattern: params.pattern, criticality: params.criticality }}
      />
    </AppShell>
  );
}
