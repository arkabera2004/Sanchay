import { AppShell } from "@/components/shell/AppShell";
import { Items } from "@/screens/sanchay/Items";
import { getItems } from "@/lib/api";

export default async function ItemsPage({ searchParams }: { searchParams: Promise<{ page?: string }> }) {
  const params = await searchParams;
  const page = Number(params.page ?? "1") || 1;
  const data = await getItems({ page });
  return (
    <AppShell>
      <Items data={data} query={{ page, page_size: data.page_size }} />
    </AppShell>
  );
}
