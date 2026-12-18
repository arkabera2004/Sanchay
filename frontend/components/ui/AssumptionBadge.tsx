import type { Rule } from "@/lib/api";
import { AppIcon } from "./AppIcon";

/** Small inline marker next to a value sourced from a rule that isn't yet
 * `official` — nothing renders for official rules. See RuleBasisChip for the
 * full description/source drill-down. */
export function AssumptionBadge({ status }: { status: Rule["status"] | undefined }) {
  if (!status || status === "official") return null;
  const label = status === "assumed" ? "Assumed" : "To verify";
  const colorClass = status === "assumed" ? "text-warning" : "text-tertiary";
  return (
    <span className={`inline-flex items-center gap-1 text-label-sm ${colorClass}`} title={label}>
      <AppIcon name="info" size="xs" />
      {label}
    </span>
  );
}
