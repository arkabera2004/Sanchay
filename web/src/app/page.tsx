import { AppShell } from "@/components/shell/AppShell";
import { Home } from "@/screens/sanchay/Home";
import { getHome } from "@/lib/api";

export default async function HomePage({ searchParams }: { searchParams: Promise<{ state?: string }> }) {
  const { state } = await searchParams;
  const data = await getHome({ state });
  return (
    <AppShell
      counts={{
        items_at_risk: data.items_at_risk,
        items_checked: data.items_checked,
        depots_checked: data.depots_checked,
        proposals_waiting: data.proposals_waiting,
      }}
    >
      <Home data={data} />
    </AppShell>
  );
}
