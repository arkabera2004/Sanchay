import { AppShell } from "@/components/shell/AppShell";
import { Depots } from "@/screens/sanchay/Depots";
import { getDepots } from "@/lib/api";

export default async function DepotsPage() {
  const data = await getDepots();
  return (
    <AppShell>
      <Depots data={data} />
    </AppShell>
  );
}
