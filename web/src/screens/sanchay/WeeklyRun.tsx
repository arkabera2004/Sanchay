import type { CoreRun, NodeRun } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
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
  const stepByKey = new Map(steps.map((s) => [s.step, s]));

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Weekly run</h1>
            {latestRun ? <Chip tone={STATUS_TONE[latestRun.status] ?? "neutral"}>{latestRun.status}</Chip> : null}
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
          const tone = row ? STATUS_TONE[row.status] ?? "neutral" : undefined;
          return (
            <div key={s.key} className={`card p-3 flex flex-col gap-1 ${row?.status === "running" ? "border-action border-2" : ""}`}>
              <span className="font-semibold text-[13px]">{s.label}</span>
              {row ? (
                <>
                  <Chip tone={tone}>{row.status}</Chip>
                  <span className="text-[11px] text-muted">{duration(row.started_at, row.ended_at) ?? ""}</span>
                  <span className="text-[11px] text-muted">
                    {Object.entries(row.counts)
                      .slice(0, 1)
                      .map(([k, v]) => `${v} ${k}`)
                      .join(", ")}
                  </span>
                </>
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
                <span className={`w-1.5 h-1.5 rounded-full shrink-0 ${s.status === "failed" ? "bg-fail" : "bg-pass"}`} />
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
              {steps.flatMap((s) => Object.entries(s.counts)).map(([k, v], i) => (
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
