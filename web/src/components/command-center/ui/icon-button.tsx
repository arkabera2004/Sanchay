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
    "bg-transparent text-icon-secondary hover:bg-surface-hover hover:text-icon-primary",
  surface:
    "bg-surface-secondary text-icon-secondary border border-subtle hover:bg-surface-elevated hover:border-default hover:text-icon-primary",
  outline:
    "bg-transparent text-icon-secondary border border-subtle hover:bg-surface-hover hover:border-default hover:text-icon-primary",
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
      ? "bg-action-primary text-on-light border border-transparent hover:bg-action-primary-hover hover:text-on-light"
      : VARIANT_CLASSES[variant];

    return (
      <button
        ref={ref}
        type={type}
        className={`inline-flex shrink-0 items-center justify-center transition-colors duration-150 ease-out active:scale-[0.96] disabled:pointer-events-none disabled:bg-action-disabled disabled:text-disabled cursor-pointer ${SIZE_CLASSES[size]} ${shapeClass} ${stateClass} ${className}`}
        {...props}
      />
    );
  },
);
