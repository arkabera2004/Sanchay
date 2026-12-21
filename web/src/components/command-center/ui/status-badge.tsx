import * as React from "react";
import type { PriorityLevel } from "../data";

export interface StatusBadgeProps {
  status: PriorityLevel | "success";
  label?: string;
  compact?: boolean;
  className?: string;
}

const CONFIG: Record<
  StatusBadgeProps["status"],
  { text: string; container: string; dot: string }
> = {
  critical: {
    text: "Critical",
    container: "border-cc-error-stroke bg-cc-error-bg text-cc-error",
    dot: "bg-cc-error-icon",
  },
  warning: {
    text: "Warning",
    container: "border-cc-warning-stroke bg-cc-warning-bg text-cc-warning",
    dot: "bg-cc-warning-icon",
  },
  info: {
    text: "Info",
    container: "border-cc-info-stroke bg-cc-info-bg text-cc-info",
    dot: "bg-cc-info-icon",
  },
  success: {
    text: "Healthy",
    container: "border-cc-success-stroke bg-cc-success-bg text-cc-success",
    dot: "bg-cc-success-icon",
  },
};

export function StatusBadge({
  status,
  label,
  compact = false,
  className = "",
}: StatusBadgeProps) {
  const cfg = CONFIG[status];
  return (
    <span
      className={`cc-type-caption inline-flex items-center gap-1.5 rounded-full border font-medium leading-none whitespace-nowrap ${
        compact ? "h-[20px] px-2" : "h-[22px] px-2.5"
      } ${cfg.container} ${className}`}
    >
      <span aria-hidden="true" className={`h-1.5 w-1.5 shrink-0 rounded-full ${cfg.dot}`} />
      <span>{label ?? cfg.text}</span>
    </span>
  );
}
