import { Card } from "./Card";
import { AppIcon } from "./AppIcon";

export interface MetricCardProps {
  label: string;
  value: string;
  sub?: string;
  trend?: "up" | "down";
  trendTone?: "success" | "warning" | "error";
}

export function MetricCard({ label, value, sub, trend, trendTone = "success" }: MetricCardProps) {
  return (
    <Card>
      <p className="text-label-sm text-tertiary">{label}</p>
      <p className="text-display-metric font-display text-primary mt-1">{value}</p>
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
