import type { ButtonHTMLAttributes } from "react";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost";
  size?: "sm" | "md";
}

const variantClasses = {
  primary:
    "bg-[var(--action-primary-default)] text-on-color hover:bg-[var(--action-primary-hover)] focus-visible:bg-[var(--action-primary-focused)] disabled:bg-[var(--action-primary-disabled)]",
  secondary:
    "bg-action text-primary hover:bg-raised focus-visible:bg-raised-2 disabled:bg-container disabled:text-quaternary",
  ghost:
    "bg-transparent text-secondary hover:bg-[var(--action-tertiary-hover)] focus-visible:bg-[var(--action-tertiary-focused)]",
} as const;

const sizeClasses = {
  sm: "h-8 px-3 text-label-sm",
  md: "h-9 px-4 text-label-md",
} as const;

export function Button({ variant = "primary", size = "md", className, ...rest }: ButtonProps) {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors duration-150 outline-none disabled:cursor-not-allowed ${variantClasses[variant]} ${sizeClasses[size]} ${className ?? ""}`}
      {...rest}
    />
  );
}
