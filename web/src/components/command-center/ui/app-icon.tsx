import * as React from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { icons, type IconName } from "../icons";

export type IconSize = "xs" | "sm" | "md" | "lg" | "xl" | "2xl" | "3xl";

export type IconTone =
  | "primary"
  | "secondary"
  | "tertiary"
  | "quaternary"
  | "on-color"
  | "success"
  | "info"
  | "neutral"
  | "warning"
  | "error";

export interface AppIconProps {
  name: IconName;
  size?: IconSize;
  tone?: IconTone;
  className?: string;
  "aria-hidden"?: boolean;
  "aria-label"?: string;
}

const SIZE_CLASSES: Record<IconSize, string> = {
  xs: "h-[var(--icon-size-xs)] w-[var(--icon-size-xs)] text-[var(--icon-size-xs)]",
  sm: "h-[var(--icon-size-sm)] w-[var(--icon-size-sm)] text-[var(--icon-size-sm)]",
  md: "h-[var(--icon-size-md)] w-[var(--icon-size-md)] text-[var(--icon-size-md)]",
  lg: "h-[var(--icon-size-lg)] w-[var(--icon-size-lg)] text-[var(--icon-size-lg)]",
  xl: "h-[var(--icon-size-xl)] w-[var(--icon-size-xl)] text-[var(--icon-size-xl)]",
  "2xl":
    "h-[var(--icon-size-2xl)] w-[var(--icon-size-2xl)] text-[var(--icon-size-2xl)]",
  "3xl":
    "h-[var(--icon-size-3xl)] w-[var(--icon-size-3xl)] text-[var(--icon-size-3xl)]",
};

const TONE_CLASSES: Record<IconTone, string> = {
  primary: "text-cc-icon-primary",
  secondary: "text-cc-icon-secondary",
  tertiary: "text-cc-icon-tertiary",
  quaternary: "text-cc-icon-quaternary",
  "on-color": "text-cc-icon-on-color",
  success: "text-cc-success-icon",
  info: "text-cc-info-icon",
  neutral: "text-cc-neutral-icon",
  warning: "text-cc-warning-icon",
  error: "text-cc-error-icon",
};

export function AppIcon({
  name,
  size = "md",
  tone,
  className = "",
  "aria-hidden": ariaHidden,
  "aria-label": ariaLabel,
}: AppIconProps) {
  const isDecorative = ariaHidden ?? !ariaLabel;
  return (
    <span
      aria-hidden={isDecorative}
      aria-label={ariaLabel}
      role={isDecorative ? undefined : "img"}
      className={`inline-flex shrink-0 items-center justify-center leading-none ${SIZE_CLASSES[size]} ${
        tone ? TONE_CLASSES[tone] : ""
      } ${className}`}
    >
      <FontAwesomeIcon
        icon={icons[name]}
        className="h-full w-full"
        aria-hidden="true"
      />
    </span>
  );
}
