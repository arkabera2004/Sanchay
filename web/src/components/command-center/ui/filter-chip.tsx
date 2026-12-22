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
  critical: "bg-cc-error-icon",
  warning: "bg-cc-warning-icon",
  info: "bg-cc-info-icon",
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
      className={`group cc-type-label-sm inline-flex h-[28px] shrink-0 items-center gap-1.5 rounded-full border px-2.5 leading-none whitespace-nowrap transition-colors duration-150 ease-out cursor-pointer ${
        selected
          ? "border-cc-active bg-cc-raised-2 text-cc-primary"
          : "border-cc-muted bg-cc-container text-cc-secondary hover:border-cc-default hover:bg-cc-raised hover:text-cc-primary"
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
          className={`cc-type-caption tabular-nums transition-colors duration-150 ${
            selected
              ? "text-cc-secondary"
              : "text-cc-tertiary group-hover:text-cc-secondary"
          }`}
        >
          {count}
        </span>
      ) : null}
    </button>
  );
}
