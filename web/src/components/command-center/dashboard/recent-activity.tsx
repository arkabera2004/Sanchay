import * as React from "react";
import type { ActivityEvent } from "../data";

export interface RecentActivityProps {
  events: ActivityEvent[];
}

const DOT_TONES: Record<ActivityEvent["tone"], string> = {
  critical: "bg-cc-error-icon",
  warning: "bg-cc-warning-icon",
  info: "bg-cc-info-icon",
  success: "bg-cc-success-icon",
};

export function RecentActivity({ events }: RecentActivityProps) {
  return (
    <section aria-label="Recent Activity" className="mt-5 pb-6">
      <div className="flex items-center justify-between gap-2 pb-2.5">
        <h2 className="cc-type-label-md text-cc-secondary">
          Recent Activity
        </h2>
        <span className="cc-type-caption uppercase tracking-[0.08em] text-cc-quaternary">
          Live feed
        </span>
      </div>

      <div className="overflow-hidden rounded-[12px] border border-cc-muted bg-cc-container">
        <ul className="divide-y divide-cc-muted">
          {events.map((event) => (
            <li
              key={event.id}
              className="cc-type-body-sm flex items-center justify-between gap-3 px-4 py-2.5 transition-colors duration-150 hover:bg-cc-raised"
            >
              <div className="flex min-w-0 items-center gap-2.5">
                <span
                  aria-hidden="true"
                  className={`h-1.5 w-1.5 shrink-0 rounded-full ${DOT_TONES[event.tone]}`}
                />
                <span className="cc-type-label-sm shrink-0 tabular-nums text-cc-primary">
                  {event.asset}
                </span>
                <span className="truncate text-cc-tertiary">
                  {event.message}
                </span>
              </div>
              <time className="cc-type-caption shrink-0 tabular-nums text-cc-tertiary">
                {event.timestamp}
              </time>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
