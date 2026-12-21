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
    "bg-cc-action-tertiary text-cc-icon-secondary hover:bg-cc-action-tertiary-hover hover:text-cc-icon-primary focus-visible:bg-cc-action-tertiary-focused disabled:bg-cc-action-tertiary-disabled",
  surface:
    "bg-cc-action text-cc-icon-secondary border border-cc-muted hover:bg-cc-raised-2 hover:border-cc-default hover:text-cc-icon-primary disabled:bg-cc-action-secondary-disabled",
  outline:
    "bg-transparent text-cc-icon-secondary border border-cc-muted hover:bg-cc-action-tertiary-hover hover:border-cc-default hover:text-cc-icon-primary disabled:border-cc-disabled",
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
      ? "bg-cc-action-primary text-cc-icon-on-color border border-transparent hover:bg-cc-action-primary-hover focus-visible:bg-cc-action-primary-focused disabled:bg-cc-action-primary-disabled"
      : VARIANT_CLASSES[variant];

    return (
      <button
        ref={ref}
        type={type}
        className={`inline-flex shrink-0 items-center justify-center transition-colors duration-150 ease-out active:scale-[0.96] disabled:pointer-events-none disabled:text-cc-icon-quaternary cursor-pointer ${SIZE_CLASSES[size]} ${shapeClass} ${stateClass} ${className}`}
        {...props}
      />
    );
  },
);
