import type { CoreRun, NodeRun } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { RunNowButton } from "@/components/sanchay/RunNowButton";

const STEPS = [
  { key: "data_intake", label: "Data Intake" },
  { key: "demand_profiler", label: "Demand Profiler" },
  { key: "forecaster", label: "Forecaster" },
  { key: "stock_policy", label: "Stock Policy" },
  { key: "cover_monitor", label: "Cover Monitor" },
  { key: "recoupment_planner", label: "Recoupment Planner" },
];

const STATUS_TONE: Record<string, "pass" | "fail" | "amber" | "neutral"> = {
  done: "pass",
  failed: "fail",
  running: "amber",
  paused: "amber",
};

function duration(start: string | null, end: string | null) {
  if (!start || !end) return null;
  const mins = (new Date(end).getTime() - new Date(start).getTime()) / 60000;
  return mins < 1 ? "<1 min" : `${mins.toFixed(0)} min`;
}

export function WeeklyRun({
  latestRun,
  steps,
  previousRuns,
}: {
  latestRun: CoreRun | null;
  steps: NodeRun[];
  previousRuns: CoreRun[];
}) {
  // Each step writes one `log` row per ctx.log() call (for the live log's
  // narrative) plus, only if it returns normally, one final `done`/`failed`
  // row - a step that pauses for consent (recoupment_planner, every real
  // run) never gets that terminal row. Pick the terminal row to represent
  // a step's status/duration/counts where one exists; otherwise, if the
  // run itself is paused, that's the step waiting on a decision.
  const terminalByKey = new Map<string, NodeRun>();
  for (const s of steps) {
    if (s.status === "done" || s.status === "failed") terminalByKey.set(s.step, s);
  }
  const stepByKey = new Map<string, NodeRun | null>(STEPS.map((s) => [s.key, terminalByKey.get(s.key) ?? null]));
  const totals = [...terminalByKey.values()].flatMap((s) => Object.entries(s.counts));
  const failedStep = steps.find((s) => s.status === "failed");

  return (
    <div className="flex flex-col gap-4">
      {failedStep ? (
        <Banner
          tone="fail"
          title={`${STEPS.find((s) => s.key === failedStep.step)?.label ?? failedStep.step} stopped: ${failedStep.notes}`}
          actions={
            <>
              <button className="btn-primary">Retry from {STEPS.find((s) => s.key === failedStep.step)?.label}</button>
              <button className="btn-secondary">Use last week&apos;s forecast</button>
            </>
          }
        />
      ) : null}
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Weekly run</h1>
            {latestRun ? <Chip tone={STATUS_TONE[latestRun.status] ?? "neutral"}><span className="capitalize">{latestRun.status}</span></Chip> : null}
          </div>
          <p className="text-body mt-1">
            {latestRun
              ? `Started ${new Date(latestRun.started_at).toLocaleString()}${latestRun.ended_at ? ` - finished ${new Date(latestRun.ended_at).toLocaleTimeString()}` : ""}`
              : "No run yet."}
          </p>
        </div>
        <RunNowButton />
      </div>

      <div className="grid grid-cols-6 gap-3">
        {STEPS.map((s) => {
          const row = stepByKey.get(s.key);
          const hasAnyRow = steps.some((r) => r.step === s.key);
          const waiting = !row && hasAnyRow && latestRun?.status === "paused";
          return (
            <div key={s.key} className="card p-3 flex flex-col gap-1">
              <span className="font-semibold text-[13px]">{s.label}</span>
              {row ? (
                <>
                  <Chip tone={STATUS_TONE[row.status] ?? "neutral"}>{row.status}</Chip>
                  <span className="text-[11px] text-muted">{duration(row.started_at, row.ended_at) ?? ""}</span>
                  <span className="text-[11px] text-muted">
                    {Object.entries(row.counts)
                      .slice(0, 1)
                      .map(([k, v]) => `${v} ${k}`)
                      .join(", ")}
                  </span>
                </>
              ) : waiting ? (
                <Chip tone="amber">Waiting for you</Chip>
              ) : (
                <span className="text-[11px] text-muted">Not started</span>
              )}
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <h2 className="text-[15px] font-semibold mb-3">Live log</h2>
          <div className="flex flex-col divide-y divide-line">
            {[...steps].reverse().map((s) => (
              <div key={s.id} className="py-2 flex items-center gap-3 text-[13px]">
                <span className="text-muted text-[12px] w-16 shrink-0">{s.started_at.slice(11, 16)}</span>
                <span
                  className={`w-1.5 h-1.5 rounded-full shrink-0 ${
                    s.status === "failed" ? "bg-fail" : s.status === "done" ? "bg-pass" : "bg-muted"
                  }`}
                />
                <span>
                  {STEPS.find((st) => st.key === s.step)?.label ?? s.step}: {s.notes || Object.entries(s.counts).map(([k, v]) => `${k}=${v}`).join(", ")}
                </span>
              </div>
            ))}
            {steps.length === 0 ? <p className="text-muted text-[13px] py-2">No steps recorded yet.</p> : null}
          </div>
        </div>

        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="text-[15px] font-semibold mb-3">This run so far</h2>
            <dl className="flex flex-col gap-2 text-[13px]">
              {totals.map(([k, v], i) => (
                <div key={i} className="flex justify-between">
                  <dt className="text-muted">{k}</dt>
                  <dd className="font-semibold">{String(v)}</dd>
                </div>
              ))}
            </dl>
          </div>

          <div className="card p-5">
            <h2 className="text-[15px] font-semibold mb-3">Previous runs</h2>
            <table className="w-full text-[13px]">
              <thead>
                <tr className="text-[11px] uppercase tracking-[0.04em] text-muted text-left">
                  <th className="py-2 font-semibold">Date</th>
                  <th className="py-2 font-semibold">Duration</th>
                  <th className="py-2 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {previousRuns.map((r) => (
                  <tr key={r.id} className="border-t border-line">
                    <td className="py-2">{new Date(r.started_at).toLocaleDateString()}</td>
                    <td className="py-2">{duration(r.started_at, r.ended_at) ?? "-"}</td>
                    <td className="py-2">
                      <Chip tone={STATUS_TONE[r.status] ?? "neutral"}>{r.status}</Chip>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
