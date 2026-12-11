import { Card } from "./Card";
import { AppIcon } from "./AppIcon";

export interface MetricCardProps {
  label: string;
  value: string;
  /** Unit/suffix shown in Geist next to the Michroma value (e.g. "/mo", "units") — never baked into `value` itself. */
  unit?: string;
  sub?: string;
  trend?: "up" | "down";
  trendTone?: "success" | "warning" | "error";
  /** "sm" for narrow contexts (e.g. the Dashboard Item panel) where text-display-metric would clip or wrap. */
  size?: "md" | "sm";
}

export function MetricCard({ label, value, unit, sub, trend, trendTone = "success", size = "md" }: MetricCardProps) {
  const valueClass = size === "sm" ? "text-display-sm" : "text-display-metric";
  return (
    <Card>
      <p className="text-label-sm text-tertiary">{label}</p>
      <p className={`${valueClass} font-display text-primary mt-1 break-words`}>
        {value}
        {unit && <span className="font-sans text-caption text-tertiary ml-1">{unit}</span>}
      </p>
      {sub && (
        <p
          className={`text-caption mt-1 flex items-center gap-1 ${
            trendTone === "success" ? "text-success" : trendTone === "warning" ? "text-warning" : "text-error"
          }`}
        >
          {trend && <AppIcon name={trend === "up" ? "arrowUp" : "arrowDown"} size="xs" />}
          {sub}
        </p>
      )}
    </Card>
  );
}
