import { AppShell } from "@/components/shell/AppShell";
import { Policy } from "@/screens/sanchay/Policy";
import { getPolicy } from "@/lib/api";

export default async function PolicyPage() {
  const data = await getPolicy();
  return (
    <AppShell>
      <Policy data={data} />
    </AppShell>
  );
}
