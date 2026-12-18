import type { ForecastHorizon } from "@/lib/api";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { StatusBadge } from "@/components/ui/StatusBadge";

/** 12-month p10-p90 band chart, as plain CSS bars — no charting library,
 * consistent with ForecastBand elsewhere on this page. */
function MonthlyBars({ months }: { months: ForecastHorizon["months"] }) {
  // Scale to the actual min(p10)-max(p90) range, not 0-max — the p10-p90
  // spread is usually a small fraction of the raw demand level, so a 0-based
  // scale would squeeze every band into a barely visible sliver.
  const min = Math.min(...months.map((m) => m.p10));
  const max = Math.max(...months.map((m) => m.p90));
  const scale = max - min || 1;
  const pad = scale * 0.1;
  const lo = min - pad;
  const hi = max + pad;
  const span = hi - lo;
  return (
    <div className="mt-3 flex items-end gap-1.5 h-32">
      {months.map((m) => {
        // Position from the container top for a value v is (1 - (v-lo)/span)*100;
        // position from the container bottom is ((v-lo)/span)*100 — using the
        // matching origin for `top`/`bottom` avoids double-negating.
        const bandTop = (1 - (m.p90 - lo) / span) * 100;
        const bandBottom = ((m.p10 - lo) / span) * 100;
        const p50Top = (1 - (m.p50 - lo) / span) * 100;
        return (
          <div key={m.month} className="flex-1 flex flex-col items-center justify-end h-full" title={`${m.month}: p50 ${m.p50.toFixed(0)}`}>
            <div className="relative w-full flex-1">
              <div
                className="absolute left-0 right-0 rounded-sm bg-[var(--action-primary-default)] opacity-30"
                style={{ top: `${bandTop}%`, bottom: `${bandBottom}%` }}
              />
              <div
                className="absolute left-0 right-0 h-0.5 bg-[var(--action-primary-default)]"
                style={{ top: `${p50Top}%` }}
              />
            </div>
            <span className="text-caption text-tertiary mt-1 [writing-mode:vertical-rl] rotate-180">
              {new Date(m.month).toLocaleDateString(undefined, { month: "short" })}
            </span>
          </div>
        );
      })}
    </div>
  );
}

export function ForecastHorizonChart({ horizon }: { horizon: ForecastHorizon }) {
  const models = Object.entries(horizon.candidate_scores);
  return (
    <div>
      <MonthlyBars months={horizon.months} />
      {models.length > 0 && (
        <div className="mt-4">
          <Table>
            <thead>
              <tr>
                <Th>Model</Th>
                <Th>MASE</Th>
                <Th>WAPE</Th>
                <Th>Result</Th>
              </tr>
            </thead>
            <tbody>
              {models.map(([name, score]) => (
                <tr key={name}>
                  <Td className={name === horizon.model ? "text-primary" : "text-tertiary"}>{name}</Td>
                  <Td className="tabular-nums text-tertiary">{score.mase !== null ? score.mase.toFixed(2) : "—"}</Td>
                  <Td className="tabular-nums text-tertiary">{(score.wape * 100).toFixed(1)}%</Td>
                  <Td>
                    {name === horizon.model && <StatusBadge status="success">Winner</StatusBadge>}
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      )}
    </div>
  );
}
