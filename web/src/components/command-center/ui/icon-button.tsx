import * as React from "react";

export interface IconButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  active?: boolean;
  variant?: "ghost" | "surface" | "outline";
  size?: "sm" | "md" | "lg";
  shape?: "circle" | "rounded";
}

const SIZE_CLASSES: Record<NonNullable<IconButtonProps["size"]>, string> = {
  sm: "h-7 w-7",
  md: "h-9 w-9",
  lg: "h-10 w-10",
};

const VARIANT_CLASSES: Record<NonNullable<IconButtonProps["variant"]>, string> = {
  ghost:
    "bg-transparent text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]",
  surface:
    "bg-[var(--surface-2)] text-[var(--text-secondary)] border border-[var(--border)] hover:bg-[var(--surface-3)] hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]",
  outline:
    "bg-transparent text-[var(--text-secondary)] border border-[var(--border)] hover:bg-[var(--surface-hover)] hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]",
};

export const IconButton = React.forwardRef<HTMLButtonElement, IconButtonProps>(
  function IconButton(
    {
      active = false,
      variant = "surface",
      size = "md",
      shape = "circle",
      className = "",
      type = "button",
      ...props
    },
    ref,
  ) {
    const shapeClass = shape === "circle" ? "rounded-full" : "rounded-[10px]";
    const stateClass = active
      ? "bg-[var(--cta-bg)] text-[var(--cta-text)] border border-transparent hover:bg-[var(--cta-bg-hover)] hover:text-[var(--cta-text)] shadow-[0_2px_10px_-2px_rgba(255,255,255,0.28)]"
      : VARIANT_CLASSES[variant];

    return (
      <button
        ref={ref}
        type={type}
        className={`inline-flex shrink-0 items-center justify-center transition-all duration-200 ease-out active:scale-[0.96] disabled:pointer-events-none disabled:opacity-40 cursor-pointer ${SIZE_CLASSES[size]} ${shapeClass} ${stateClass} ${className}`}
        {...props}
      />
    );
  },
);
