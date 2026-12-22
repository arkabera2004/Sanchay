import { AppShell } from "@/components/shell/AppShell";
import { Accuracy } from "@/screens/sanchay/Accuracy";
import { getAccuracy } from "@/lib/api";

export default async function AccuracyPage({ searchParams }: { searchParams: Promise<{ weeks?: string }> }) {
  const { weeks: weeksParam } = await searchParams;
  const weeks = Number(weeksParam ?? "12") || 12;
  const data = await getAccuracy(weeks);
  return (
    <AppShell>
      <Accuracy data={data} />
    </AppShell>
  );
}
