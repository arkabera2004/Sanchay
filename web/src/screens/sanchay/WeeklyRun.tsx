import type { CoreRun, NodeRun } from "@/lib/api";
import { formatShortDate } from "@/lib/format";
import { formatDecisionTime } from "@/lib/time";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { RunNowButton } from "@/components/sanchay/RunNowButton";
import { RetryRunButton } from "@/components/sanchay/RetryRunButton";
import { RunLivePoller } from "@/components/sanchay/RunLivePoller";
import { AppIcon, type IconName } from "@/components/ui/icons";

const STEPS: { key: string; label: string; icon: IconName; tileClass: string }[] = [
  { key: "data_intake", label: "Data Intake", icon: "agent-data-intake", tileClass: "source-tile-imms" },
  { key: "demand_profiler", label: "Demand Profiler", icon: "agent-demand-profiler", tileClass: "bg-violet-bg text-violet" },
  { key: "forecaster", label: "Forecaster", icon: "agent-forecaster", tileClass: "bg-action-bg text-action" },
  { key: "stock_policy", label: "Stock Policy", icon: "agent-stock-policy", tileClass: "bg-surface-2 text-ink" },
  { key: "cover_monitor", label: "Cover Monitor", icon: "agent-cover-monitor", tileClass: "bg-violet-bg text-violet" },
  { key: "recoupment_planner", label: "Recoupment Planner", icon: "agent-recoupment-planner", tileClass: "source-tile-udm" },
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

function humanizeKey(key: string): string {
  return key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, " ");
}

function formatCountValue(v: unknown): string {
  return typeof v === "number" ? v.toLocaleString("en-IN") : String(v);
}

function sentenceCase(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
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
      <RunLivePoller status={latestRun?.status ?? null} />
      {failedStep ? (
        <Banner
          tone="fail"
          title={`${STEPS.find((s) => s.key === failedStep.step)?.label ?? failedStep.step} stopped: ${failedStep.notes}`}
          actions={
            <>
              <RetryRunButton
                runId={latestRun!.id}
                label={STEPS.find((s) => s.key === failedStep.step)?.label ?? failedStep.step}
              />
              <button className="btn-secondary" disabled title="Not available yet">
                Use last week&apos;s forecast
              </button>
            </>
          }
        />
      ) : null}
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="ts-title">Weekly run</h1>
            {latestRun ? <Chip tone={STATUS_TONE[latestRun.status] ?? "neutral"}><span className="capitalize">{latestRun.status}</span></Chip> : null}
          </div>
          <p className="text-body mt-1">
            {latestRun
              ? failedStep && latestRun.ended_at
                ? `Started ${formatDecisionTime(latestRun.started_at)}. Stopped at step ${
                    STEPS.findIndex((s) => s.key === failedStep.step) + 1
                  } of ${STEPS.length} after ${duration(latestRun.started_at, latestRun.ended_at)}.`
                : `Started ${formatDecisionTime(latestRun.started_at)}${latestRun.ended_at ? `, finished ${formatDecisionTime(latestRun.ended_at)}` : ""}`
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
              <span className={`w-8 h-8 rounded-lg flex items-center justify-center mb-1 ${s.tileClass}`}>
                <AppIcon name={s.icon} />
              </span>
              <span className="font-semibold ts-body">{s.label}</span>
              {row ? (
                <>
                  <Chip tone={STATUS_TONE[row.status] ?? "neutral"}>{sentenceCase(row.status)}</Chip>
                  <span className="ts-table-header text-muted">{duration(row.started_at, row.ended_at) ?? ""}</span>
                  <span className="ts-table-header text-muted">
                    {Object.entries(row.counts)
                      .slice(0, 1)
                      .map(([k, v]) => `${formatCountValue(v)} ${humanizeKey(k).toLowerCase()}`)
                      .join(", ")}
                  </span>
                </>
              ) : waiting ? (
                <Chip tone="amber">Waiting for you</Chip>
              ) : (
                <span className="ts-table-header text-muted">Not started</span>
              )}
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <h2 className="ts-section font-semibold mb-3">Live log</h2>
          <div className="flex flex-col divide-y divide-line">
            {[...steps].reverse().map((s) => (
              <div key={s.id} className="py-2 flex items-center gap-3 ts-body">
                <span className="text-muted ts-small w-16 shrink-0">{s.started_at.slice(11, 16)}</span>
                <span
                  className={`w-1.5 h-1.5 rounded-full shrink-0 ${
                    s.status === "failed" ? "bg-fail" : s.status === "done" ? "bg-pass" : "bg-muted"
                  }`}
                />
                <span>
                  {STEPS.find((st) => st.key === s.step)?.label ?? s.step}:{" "}
                  {s.notes || Object.entries(s.counts).map(([k, v]) => `${formatCountValue(v)} ${humanizeKey(k).toLowerCase()}`).join(", ")}
                </span>
              </div>
            ))}
            {steps.length === 0 ? <p className="text-muted ts-body py-2">No steps recorded yet.</p> : null}
          </div>
        </div>

        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">This run so far</h2>
            <dl className="flex flex-col gap-2 ts-body">
              {totals.map(([k, v], i) => (
                <div key={i} className="flex justify-between">
                  <dt className="text-muted">{humanizeKey(k)}</dt>
                  <dd className="font-semibold">{formatCountValue(v)}</dd>
                </div>
              ))}
            </dl>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Previous runs</h2>
            <table className="w-full ts-body">
              <thead>
                <tr className="ts-table-header text-muted text-left">
                  <th className="py-2 font-semibold">Date</th>
                  <th className="py-2 font-semibold">Duration</th>
                  <th className="py-2 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {previousRuns.map((r) => (
                  <tr key={r.id} className="border-t border-line">
                    <td className="py-2">{formatShortDate(r.started_at)}</td>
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
