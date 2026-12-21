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
    container:
      "border-[var(--status-critical-border)] bg-[var(--status-critical-soft)] text-[#f28185]",
    dot: "bg-[var(--status-critical)]",
  },
  warning: {
    text: "Warning",
    container:
      "border-[var(--status-warning-border)] bg-[var(--status-warning-soft)] text-[#efb065]",
    dot: "bg-[var(--status-warning)]",
  },
  info: {
    text: "Info",
    container:
      "border-[var(--status-info-border)] bg-[var(--status-info-soft)] text-[#b8c2cf]",
    dot: "bg-[var(--status-info)]",
  },
  success: {
    text: "Healthy",
    container:
      "border-[var(--status-success-border)] bg-[var(--status-success-soft)] text-[#6bd1a2]",
    dot: "bg-[var(--status-success)]",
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
