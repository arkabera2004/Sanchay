import { AppShell } from "@/components/shell/AppShell";
import { Home } from "@/screens/sanchay/Home";
import { getHome, getSnapshot } from "@/lib/api";

// Each state fixture belongs to exactly one endpoint (S6.18) - of the
// states this route can show, s01/s02/s03/s13 are "home" fixtures and
// s05 is a "snapshot" fixture; passing the wrong one 404s.
const HOME_STATES = new Set(["s01", "s02", "s03", "s13"]);
const SNAPSHOT_STATES = new Set(["s05"]);

export default async function HomePage({ searchParams }: { searchParams: Promise<{ state?: string }> }) {
  const { state } = await searchParams;
  const [data, snapshot] = await Promise.all([
    getHome({ state: state && HOME_STATES.has(state) ? state : undefined }),
    getSnapshot({ state: state && SNAPSHOT_STATES.has(state) ? state : undefined }),
  ]);
  return (
    <AppShell
      counts={{
        items_at_risk: data.items_at_risk,
        items_checked: data.items_checked,
        depots_checked: data.depots_checked,
        proposals_waiting: data.proposals_waiting,
      }}
    >
      <Home data={data} snapshot={snapshot} />
    </AppShell>
  );
}
