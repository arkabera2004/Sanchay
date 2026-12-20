import { AppShell } from "@/components/shell/AppShell";
import { WeeklyRun } from "@/screens/sanchay/WeeklyRun";
import { listRuns, getRunDetail } from "@/lib/api";

export default async function RunPage() {
  const runs = await listRuns(20);
  const latestRun = runs[0] ?? null;
  const detail = latestRun ? await getRunDetail(latestRun.id) : null;
  return (
    <AppShell>
      <WeeklyRun latestRun={latestRun} steps={detail?.steps ?? []} previousRuns={runs.slice(1)} />
    </AppShell>
  );
}
