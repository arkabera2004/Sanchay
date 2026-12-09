import { AppIcon } from "./AppIcon";
import type { IconName } from "@/lib/icons";

export interface IconButtonProps {
  icon: IconName;
  label: string;
  variant?: "ghost" | "subtle" | "inverse";
  size?: "sm" | "md" | "lg";
  onClick?: () => void;
  className?: string;
}

const sizeClasses = {
  sm: "h-8 w-8",
  md: "h-9 w-9",
  lg: "h-10 w-10",
} as const;

const variantClasses = {
  ghost:
    "bg-transparent text-icon-secondary hover:bg-[var(--action-tertiary-hover)] focus-visible:bg-[var(--action-tertiary-focused)]",
  subtle:
    "bg-action text-icon-secondary hover:bg-raised focus-visible:bg-raised-2",
  inverse:
    "bg-[var(--action-primary-default)] text-icon-on-color hover:bg-[var(--action-primary-hover)] focus-visible:bg-[var(--action-primary-focused)]",
} as const;

export function IconButton({
  icon,
  label,
  variant = "ghost",
  size = "md",
  onClick,
  className,
}: IconButtonProps) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      onClick={onClick}
      className={`inline-flex items-center justify-center rounded-lg transition-colors duration-150 outline-none ${sizeClasses[size]} ${variantClasses[variant]} ${className ?? ""}`}
    >
      <AppIcon name={icon} size="md" />
    </button>
  );
}
