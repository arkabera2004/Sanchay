import * as React from "react";
import type { IconName } from "../icons";
import { AppIcon, type IconSize } from "./app-icon";

export interface IconButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  icon: IconName;
  label: string;
  variant?: "ghost" | "subtle" | "inverse";
  size?: "sm" | "md" | "lg";
  shape?: "circle" | "rounded";
  iconSize?: IconSize;
}

const SIZE_CLASSES: Record<NonNullable<IconButtonProps["size"]>, string> = {
  sm: "h-8 w-8",
  md: "h-9 w-9",
  lg: "h-10 w-10",
};

const DEFAULT_ICON_SIZES: Record<
  NonNullable<IconButtonProps["size"]>,
  IconSize
> = {
  sm: "sm",
  md: "md",
  lg: "lg",
};

const VARIANT_CLASSES: Record<
  NonNullable<IconButtonProps["variant"]>,
  string
> = {
  ghost:
    "bg-cc-action-tertiary text-cc-icon-tertiary hover:bg-cc-action-tertiary-hover hover:text-cc-icon-secondary active:bg-cc-action-tertiary-focused active:text-cc-icon-primary focus-visible:bg-cc-action-tertiary-focused disabled:bg-cc-action-tertiary-disabled",
  subtle:
    "bg-cc-action text-cc-icon-secondary border border-cc-muted hover:bg-cc-raised hover:border-cc-default hover:text-cc-icon-primary focus-visible:bg-cc-action-secondary-focused disabled:bg-cc-action-secondary-disabled",
  inverse:
    "bg-cc-action-primary text-cc-icon-on-color border border-transparent hover:bg-cc-action-primary-hover focus-visible:bg-cc-action-primary-focused disabled:bg-cc-action-primary-disabled",
};

export const IconButton = React.forwardRef<HTMLButtonElement, IconButtonProps>(
  function IconButton(
    {
      icon,
      label,
      variant = "subtle",
      size = "md",
      shape = "circle",
      iconSize,
      className = "",
      type = "button",
      ...props
    },
    ref,
  ) {
    const shapeClass = shape === "circle" ? "rounded-full" : "rounded-[10px]";

    return (
      <button
        ref={ref}
        type={type}
        aria-label={label}
        title={label}
        className={`inline-flex shrink-0 items-center justify-center transition-colors duration-150 ease-out active:scale-[0.96] disabled:pointer-events-none disabled:text-cc-icon-quaternary cursor-pointer ${SIZE_CLASSES[size]} ${shapeClass} ${VARIANT_CLASSES[variant]} ${className}`}
        {...props}
      >
        <AppIcon name={icon} size={iconSize ?? DEFAULT_ICON_SIZES[size]} />
      </button>
    );
  },
);
