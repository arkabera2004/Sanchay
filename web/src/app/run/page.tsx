import { AppShell } from "@/components/shell/AppShell";
import { WeeklyRun } from "@/screens/sanchay/WeeklyRun";
import { listRuns, getRunDetail } from "@/lib/api";

// Weekly run has no backend fixture (it reads core's generic GET /runs,
// not a /sanchay/* endpoint `state` already covers) - S13 is reproduced
// here as a local, frontend-only fixture instead.
const S13_FIXTURE = {
  latestRun: {
    id: "s13-fixture", kind: "weekly", status: "failed",
    started_at: "2026-12-07T02:10:00+00:00", ended_at: "2026-12-07T02:31:00+00:00", params: {},
  },
  steps: [
    { id: 1, run_id: "s13-fixture", step: "data_intake", status: "done", started_at: "2026-12-07T02:10:00+00:00", ended_at: "2026-12-07T02:16:00+00:00", counts: { depots: 12, vendors: 180, items: 260 }, notes: "" },
    { id: 2, run_id: "s13-fixture", step: "demand_profiler", status: "done", started_at: "2026-12-07T02:16:00+00:00", ended_at: "2026-12-07T02:25:00+00:00", counts: { profiled_pairs: 2840 }, notes: "" },
    { id: 3, run_id: "s13-fixture", step: "forecaster", status: "failed", started_at: "2026-12-07T02:25:00+00:00", ended_at: "2026-12-07T02:31:00+00:00", counts: {}, notes: "212 items had no issue history after cleaning" },
  ],
  previousRuns: [],
};

export default async function RunPage({ searchParams }: { searchParams: Promise<{ state?: string }> }) {
  const { state } = await searchParams;
  if (state === "s13") {
    return (
      <AppShell>
        <WeeklyRun latestRun={S13_FIXTURE.latestRun} steps={S13_FIXTURE.steps} previousRuns={S13_FIXTURE.previousRuns} />
      </AppShell>
    );
  }
  const runs = await listRuns(20);
  const latestRun = runs[0] ?? null;
  const detail = latestRun ? await getRunDetail(latestRun.id) : null;
  return (
    <AppShell>
      <WeeklyRun latestRun={latestRun} steps={detail?.steps ?? []} previousRuns={runs.slice(1)} />
    </AppShell>
  );
}
