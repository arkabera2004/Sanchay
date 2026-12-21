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
    container: "border-critical-stroke bg-critical-subtle text-critical",
    dot: "bg-critical",
  },
  warning: {
    text: "Warning",
    container: "border-warning-stroke bg-warning-subtle text-warning",
    dot: "bg-warning",
  },
  info: {
    text: "Info",
    container: "border-info-stroke bg-info-subtle text-info",
    dot: "bg-info",
  },
  success: {
    text: "Healthy",
    container: "border-success-stroke bg-success-subtle text-success",
    dot: "bg-success",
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
      className={`inline-flex items-center gap-1.5 rounded-full border font-medium leading-none tracking-[0.015em] whitespace-nowrap ${
        compact ? "h-[20px] px-2 text-[10.5px]" : "h-[22px] px-2.5 text-[11px]"
      } ${cfg.container} ${className}`}
    >
      <span aria-hidden="true" className={`h-1.5 w-1.5 shrink-0 rounded-full ${cfg.dot}`} />
      <span>{label ?? cfg.text}</span>
    </span>
  );
}
