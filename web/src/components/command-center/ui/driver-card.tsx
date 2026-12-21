import * as React from "react";
import { Phone, MessageSquare, Sparkles } from "../icons";
import { IconButton } from "./icon-button";

export interface DriverCardProps {
  name: string;
  statusText: string;
  initials?: string;
  active?: boolean;
  className?: string;
}

function getInitials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");
}

export function DriverCard({
  name,
  statusText,
  initials,
  active = true,
  className = "",
}: DriverCardProps) {
  return (
    <div
      className={`rounded-[12px] border border-cc-muted bg-cc-raised p-3 transition-colors duration-150 hover:border-cc-default ${className}`}
    >
      <div className="flex items-center justify-between gap-2.5">
        <div className="flex min-w-0 items-center gap-2.5">
          <div className="cc-type-caption relative flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-cc-default bg-cc-raised-2 font-medium tracking-[0.04em] text-cc-primary">
            {initials ?? getInitials(name)}
            {active ? (
              <span
                aria-hidden="true"
                className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border-2 border-cc-raised bg-cc-success-icon"
              />
            ) : null}
          </div>
          <div className="min-w-0">
            <div className="cc-type-label-md truncate text-cc-primary">
              {name}
            </div>
            <div className="cc-type-caption mt-0.5 flex items-center gap-1 truncate text-cc-tertiary">
              <Sparkles
                className="h-3 w-3 shrink-0 text-cc-icon-secondary"
                strokeWidth={1.7}
                aria-hidden="true"
              />
              <span className="truncate">{statusText}</span>
            </div>
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-1.5">
          <IconButton
            size="sm"
            variant="outline"
            aria-label={`Message ${name}`}
            className="text-cc-icon-tertiary"
          >
            <MessageSquare className="h-3.5 w-3.5" strokeWidth={1.6} />
          </IconButton>
          <IconButton
            size="sm"
            variant="outline"
            aria-label={`Call ${name}`}
            className="text-cc-icon-tertiary"
          >
            <Phone className="h-3.5 w-3.5" strokeWidth={1.6} />
          </IconButton>
        </div>
      </div>
    </div>
  );
}
