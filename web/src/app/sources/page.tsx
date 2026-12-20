import { AppShell } from "@/components/shell/AppShell";
import { Sources } from "@/screens/sanchay/Sources";
import { getSources } from "@/lib/api";

export default async function SourcesPage() {
  const data = await getSources();
  return (
    <AppShell>
      <Sources data={data} />
    </AppShell>
  );
}
