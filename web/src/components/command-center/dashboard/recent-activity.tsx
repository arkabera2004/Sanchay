import * as React from "react";
import type { ActivityEvent } from "../data";

export interface RecentActivityProps {
  events: ActivityEvent[];
}

const DOT_TONES: Record<ActivityEvent["tone"], string> = {
  critical: "bg-critical",
  warning: "bg-warning",
  info: "bg-info",
  success: "bg-success",
};

export function RecentActivity({ events }: RecentActivityProps) {
  return (
    <section aria-label="Recent Activity" className="mt-5 pb-6">
      <div className="flex items-center justify-between gap-2 pb-2.5">
        <h2 className="text-[12.5px] font-medium tracking-[0.005em] text-secondary">
          Recent Activity
        </h2>
        <span className="text-[10.5px] uppercase tracking-[0.08em] text-muted">
          Live feed
        </span>
      </div>

      <div className="overflow-hidden rounded-[12px] border border-subtle bg-surface-primary">
        <ul className="divide-y divide-subtle">
          {events.map((event) => (
            <li
              key={event.id}
              className="flex items-center justify-between gap-3 px-4 py-2.5 text-[11.5px] transition-colors duration-150 hover:bg-surface-hover"
            >
              <div className="flex min-w-0 items-center gap-2.5">
                <span
                  aria-hidden="true"
                  className={`h-1.5 w-1.5 shrink-0 rounded-full ${DOT_TONES[event.tone]}`}
                />
                <span className="shrink-0 tabular-nums font-medium text-primary">
                  {event.asset}
                </span>
                <span className="truncate text-tertiary">
                  {event.message}
                </span>
              </div>
              <time className="shrink-0 tabular-nums text-[10.5px] text-muted">
                {event.timestamp}
              </time>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
