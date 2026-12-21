import * as React from "react";
import type { PriorityLevel } from "../data";

export interface FilterChipProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  label: string;
  count?: number;
  selected?: boolean;
  tone?: PriorityLevel;
}

const DOT_CLASSES: Record<PriorityLevel, string> = {
  critical: "bg-[var(--status-critical)]",
  warning: "bg-[var(--status-warning)]",
  info: "bg-[var(--status-info)]",
};

export function FilterChip({
  label,
  count,
  selected = false,
  tone,
  className = "",
  type = "button",
  ...props
}: FilterChipProps) {
  return (
    <button
      type={type}
      aria-pressed={selected}
      className={`group inline-flex h-[28px] shrink-0 items-center gap-1.5 rounded-full border px-2.5 text-[11.5px] font-medium leading-none tracking-[0.01em] whitespace-nowrap transition-all duration-150 ease-out cursor-pointer ${
        selected
          ? "border-[var(--border-highlight)] bg-[var(--surface-elevated)] text-[var(--text-primary)] shadow-[0_1px_0_0_rgba(255,255,255,0.06)_inset]"
          : "border-[var(--border)] bg-[var(--surface-1)] text-[var(--text-secondary)] hover:border-[var(--border-strong)] hover:bg-[var(--surface-2)] hover:text-[var(--text-primary)]"
      } ${className}`}
      {...props}
    >
      {tone ? (
        <span
          aria-hidden="true"
          className={`h-1.5 w-1.5 shrink-0 rounded-full ${DOT_CLASSES[tone]}`}
        />
      ) : null}
      <span>{label}</span>
      {typeof count === "number" ? (
        <span
          className={`tabular-nums text-[10.5px] font-medium transition-colors duration-150 ${
            selected
              ? "text-[var(--text-secondary)]"
              : "text-[var(--text-muted)] group-hover:text-[var(--text-tertiary)]"
          }`}
        >
          {count}
        </span>
      ) : null}
    </button>
  );
}
