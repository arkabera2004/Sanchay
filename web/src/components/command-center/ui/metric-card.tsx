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
  normal: "text-cc-primary",
  warning: "text-cc-warning",
  critical: "text-cc-error",
};

const DELTA_TONE_CLASSES: Record<NonNullable<MetricCardProps["tone"]>, string> = {
  normal: "text-cc-tertiary",
  warning: "text-cc-warning",
  critical: "text-cc-error",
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
      className={`group rounded-[12px] border border-cc-muted bg-cc-raised px-3 py-2.5 transition-colors duration-150 hover:border-cc-default hover:bg-cc-raised-2 ${className}`}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="cc-type-caption uppercase tracking-[0.06em] text-cc-tertiary">
          {label}
        </span>
        {Icon ? (
          <Icon
            className="h-3.5 w-3.5 shrink-0 text-cc-icon-tertiary transition-colors duration-150 group-hover:text-cc-icon-secondary"
            strokeWidth={1.6}
            aria-hidden="true"
          />
        ) : null}
      </div>
      <div className="mt-1.5 flex items-baseline justify-between gap-1.5">
        <div className="flex items-baseline gap-1 tabular-nums">
          <span
            className={`cc-type-heading-md leading-none ${VALUE_TONE_CLASSES[tone]}`}
          >
            {value}
          </span>
          {unit ? (
            <span className="cc-type-caption text-cc-tertiary">{unit}</span>
          ) : null}
        </div>
        {delta ? (
          <span
            className={`cc-type-caption tabular-nums font-medium leading-none ${DELTA_TONE_CLASSES[tone]}`}
          >
            {delta}
          </span>
        ) : null}
      </div>
    </div>
  );
}
