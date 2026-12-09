import type { HTMLAttributes } from "react";

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  elevated?: boolean;
}

export function Card({ elevated = false, className, ...rest }: CardProps) {
  return (
    <div
      className={`rounded-xl border border-muted bg-raised p-4 ${
        elevated ? "transition-[border-color,transform] duration-200 hover:border-default hover:-translate-y-px" : ""
      } ${className ?? ""}`}
      {...rest}
    />
  );
}
