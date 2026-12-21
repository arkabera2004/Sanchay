import * as React from "react";
import type { IconComponent } from "../icons";

export interface MetricCardProps {
  label: string;
  value: string;
  unit?: string;
  delta?: string;
  tone?: "normal" | "warning" | "critical";
  icon?: IconComponent;
  className?: string;
}

const VALUE_TONE_CLASSES: Record<NonNullable<MetricCardProps["tone"]>, string> = {
  normal: "text-primary",
  warning: "text-warning",
  critical: "text-critical",
};

const DELTA_TONE_CLASSES: Record<NonNullable<MetricCardProps["tone"]>, string> = {
  normal: "text-muted",
  warning: "text-warning",
  critical: "text-critical",
};

export function MetricCard({
  label,
  value,
  unit,
  delta,
  tone = "normal",
  icon: Icon,
  className = "",
}: MetricCardProps) {
  return (
    <div
      className={`group rounded-[12px] border border-subtle bg-surface-secondary px-3 py-2.5 transition-colors duration-150 hover:border-default hover:bg-surface-tertiary ${className}`}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[10.5px] font-medium uppercase tracking-[0.06em] text-muted">
          {label}
        </span>
        {Icon ? (
          <Icon
            className="h-3.5 w-3.5 shrink-0 text-icon-muted transition-colors duration-150 group-hover:text-icon-secondary"
            strokeWidth={1.6}
            aria-hidden="true"
          />
        ) : null}
      </div>
      <div className="mt-1.5 flex items-baseline justify-between gap-1.5">
        <div className="flex items-baseline gap-0.5 tabular-nums">
          <span
            className={`text-[18px] font-medium leading-none tracking-[-0.02em] ${VALUE_TONE_CLASSES[tone]}`}
          >
            {value}
          </span>
          {unit ? (
            <span className="text-[11px] font-normal text-tertiary">
              {unit}
            </span>
          ) : null}
        </div>
        {delta ? (
          <span
            className={`tabular-nums text-[10px] font-medium leading-none ${DELTA_TONE_CLASSES[tone]}`}
          >
            {delta}
          </span>
        ) : null}
      </div>
    </div>
  );
}
