"use client";

import type { Depot, ExceptionRow } from "@/lib/api";

const STATUS_COLOR: Record<string, string> = {
  critical: "var(--status-critical)",
  warning: "var(--status-warning)",
  healthy: "var(--status-success)",
};

function worstStatus(depotId: number, exceptions: ExceptionRow[]): "critical" | "warning" | "healthy" {
  const forDepot = exceptions.filter((e) => e.depot.id === depotId);
  if (forDepot.some((e) => e.priority === "critical")) return "critical";
  if (forDepot.some((e) => e.priority === "warning")) return "warning";
  return "healthy";
}

/** Muted dark stage with depots plotted from lat/lng — no map library, per the master prompt. */
export function DepotMap({ depots, exceptions }: { depots: Depot[]; exceptions: ExceptionRow[] }) {
  const lats = depots.map((d) => d.lat);
  const lngs = depots.map((d) => d.lng);
  const minLat = Math.min(...lats, 0);
  const maxLat = Math.max(...lats, 1);
  const minLng = Math.min(...lngs, 0);
  const maxLng = Math.max(...lngs, 1);

  const project = (depot: Depot) => {
    const x = ((depot.lng - minLng) / (maxLng - minLng || 1)) * 90 + 5;
    const y = (1 - (depot.lat - minLat) / (maxLat - minLat || 1)) * 90 + 5;
    return { x, y };
  };

  return (
    <div className="relative h-full min-h-[220px] w-full rounded-xl bg-container border border-muted overflow-hidden">
      {depots.map((depot) => {
        const { x, y } = project(depot);
        const status = worstStatus(depot.id, exceptions);
        return (
          <div
            key={depot.id}
            title={`${depot.name} (${status})`}
            className="absolute flex items-center justify-center"
            style={{ left: `${x}%`, top: `${y}%`, transform: "translate(-50%, -50%)" }}
          >
            <span
              className="block h-2.5 w-2.5 rounded-full"
              style={{ backgroundColor: STATUS_COLOR[status], boxShadow: `0 0 8px ${STATUS_COLOR[status]}` }}
            />
          </div>
        );
      })}
    </div>
  );
}
