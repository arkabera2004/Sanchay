import type { NpqBreakdown } from "@/lib/api";

const ROWS: { key: keyof NpqBreakdown; label: string; format: (v: number) => string }[] = [
  { key: "lead_time_days", label: "Lead time", format: (v) => `${v.toFixed(0)} days` },
  { key: "coverage_days", label: "Coverage period", format: (v) => `${v.toFixed(0)} days` },
  { key: "daily_rate", label: "Daily rate", format: (v) => `${v.toFixed(1)}/day` },
  { key: "requirement", label: "Requirement (lead time + coverage)", format: (v) => v.toFixed(0) },
  { key: "safety_stock", label: "+ Safety stock", format: (v) => v.toFixed(0) },
  { key: "on_hand", label: "− On hand", format: (v) => v.toFixed(0) },
  { key: "dues", label: "− Dues", format: (v) => v.toFixed(0) },
  { key: "pre_cap_npq", label: "= NPQ before cap", format: (v) => v.toFixed(0) },
];

/** Line-item breakdown behind a demand proposal's NPQ — see compute_npq
 * ("derived from ECR SI 136"). Nothing renders if the proposal predates this
 * field (empty object from the API). */
export function NpqBreakdownList({ breakdown }: { breakdown: NpqBreakdown | Record<string, never> }) {
  if (!("final_npq" in breakdown)) return null;
  return (
    <dl className="mt-2 space-y-1 text-caption">
      {ROWS.map(({ key, label, format }) => (
        <div key={key} className="flex justify-between">
          <dt className="text-tertiary">{label}</dt>
          <dd className="text-secondary tabular-nums">{format(breakdown[key] as number)}</dd>
        </div>
      ))}
      {breakdown.cap_value !== null && (
        <div className="flex justify-between">
          <dt className="text-tertiary">Cap ceiling{breakdown.cap_value < breakdown.pre_cap_npq ? " (applied)" : ""}</dt>
          <dd className={`tabular-nums ${breakdown.cap_value < breakdown.pre_cap_npq ? "text-warning" : "text-tertiary"}`}>
            {breakdown.cap_value.toFixed(0)}
          </dd>
        </div>
      )}
      <div className="flex justify-between pt-1 border-t border-muted">
        <dt className="text-primary">Final NPQ</dt>
        <dd className="text-primary tabular-nums">{breakdown.final_npq.toFixed(0)}</dd>
      </div>
    </dl>
  );
}
