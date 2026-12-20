import { AppShell } from "@/components/shell/AppShell";
import { Accuracy } from "@/screens/sanchay/Accuracy";
import { getAccuracy } from "@/lib/api";

export default async function AccuracyPage() {
  const data = await getAccuracy(12);
  return (
    <AppShell>
      <Accuracy data={data} />
    </AppShell>
  );
}
