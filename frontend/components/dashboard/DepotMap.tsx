"use client";

import { useState } from "react";
import type { Depot, ExceptionRow } from "@/lib/api";

const STATUS_COLOR: Record<string, string> = {
  critical: "var(--status-critical)",
  warning: "var(--status-warning)",
  healthy: "var(--status-success)",
};

interface DepotStats {
  total: number;
  critical: number;
  warning: number;
  status: "critical" | "warning" | "healthy";
}

function statsFor(depotId: number, exceptions: ExceptionRow[]): DepotStats {
  const forDepot = exceptions.filter((e) => e.depot.id === depotId);
  const critical = forDepot.filter((e) => e.priority === "critical").length;
  const warning = forDepot.filter((e) => e.priority === "warning").length;
  const total = forDepot.length;
  // Colour by this depot's own share of critical exceptions, not "any critical item
  // present" — the latter makes almost every dot red once a network has more than a
  // couple dozen items per depot (see docs/DECISIONS.md, Round 3 B3).
  const share = total > 0 ? critical / total : 0;
  const status: DepotStats["status"] = share >= 0.5 ? "critical" : total > 0 && share > 0 ? "warning" : "healthy";
  return { total, critical, warning, status };
}

/** Muted dark stage with depots plotted from lat/lng — no map library, per the master prompt. */
export function DepotMap({
  depots,
  exceptions,
  onDepotClick,
}: {
  depots: Depot[];
  exceptions: ExceptionRow[];
  onDepotClick?: (depotId: number) => void;
}) {
  const [hovered, setHovered] = useState<number | null>(null);

  const lats = depots.map((d) => d.lat);
  const lngs = depots.map((d) => d.lng);
  const minLat = Math.min(...lats, 0);
  const maxLat = Math.max(...lats, 1);
  const minLng = Math.min(...lngs, 0);
  const maxLng = Math.max(...lngs, 1);
  const maxItems = Math.max(...depots.map((d) => statsFor(d.id, exceptions).total), 1);

  const project = (depot: Depot) => {
    const x = ((depot.lng - minLng) / (maxLng - minLng || 1)) * 90 + 5;
    const y = (1 - (depot.lat - minLat) / (maxLat - minLat || 1)) * 90 + 5;
    return { x, y };
  };

  return (
    <div className="relative h-full min-h-[220px] w-full rounded-xl bg-container border border-muted overflow-hidden">
      {depots.map((depot) => {
        const { x, y } = project(depot);
        const stats = statsFor(depot.id, exceptions);
        // Dot size scales with how many open exceptions this depot has, relative to
        // the busiest depot — a rough stand-in for "item count" (we don't have a
        // per-depot stocked-item total without another query, and exception count is
        // the data already on screen).
        const size = 8 + (stats.total / maxItems) * 12;
        return (
          <div
            key={depot.id}
            className="absolute flex items-center justify-center"
            style={{ left: `${x}%`, top: `${y}%`, transform: "translate(-50%, -50%)" }}
          >
            <button
              type="button"
              aria-label={`${depot.name}: ${stats.critical} critical, ${stats.warning} warning`}
              onMouseEnter={() => setHovered(depot.id)}
              onMouseLeave={() => setHovered((h) => (h === depot.id ? null : h))}
              onClick={() => onDepotClick?.(depot.id)}
              className="block rounded-full cursor-pointer"
              style={{
                width: size,
                height: size,
                backgroundColor: STATUS_COLOR[stats.status],
                boxShadow: `0 0 8px ${STATUS_COLOR[stats.status]}`,
              }}
            />
            {hovered === depot.id && (
              <div className="absolute bottom-full mb-2 z-10 whitespace-nowrap rounded-md border border-muted bg-raised px-2.5 py-1.5 text-caption shadow-xl">
                <p className="text-secondary font-medium">{depot.name}</p>
                <p className="text-tertiary">
                  {stats.critical} critical · {stats.warning} warning · {stats.total} total
                </p>
              </div>
            )}
          </div>
        );
      })}

      <div className="absolute bottom-3 right-3 flex items-center gap-3 rounded-md border border-muted bg-container px-2.5 py-1.5 text-caption text-tertiary">
        {(["healthy", "warning", "critical"] as const).map((status) => (
          <span key={status} className="flex items-center gap-1.5">
            <span className="block h-2 w-2 rounded-full" style={{ backgroundColor: STATUS_COLOR[status] }} />
            {status === "healthy" ? "Healthy" : status === "warning" ? "Warning" : "Critical"}
          </span>
        ))}
      </div>
    </div>
  );
}
