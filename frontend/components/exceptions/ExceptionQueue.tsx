"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { api, type ExceptionRow } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { FilterChip } from "@/components/ui/FilterChip";
import { StatusBadge, type Status } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { AppIcon } from "@/components/ui/AppIcon";

const PRIORITY_TO_STATUS: Record<string, Status> = { critical: "critical", warning: "warning", info: "info" };

type Filter = { kind: "all" } | { kind: "priority"; value: string } | { kind: "status"; value: string } | { kind: "today" };

function isToday(iso: string): boolean {
  const d = new Date(iso);
  const now = new Date();
  return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth() && d.getDate() === now.getDate();
}

function matchesFilter(e: ExceptionRow, filter: Filter): boolean {
  if (filter.kind === "all") return true;
  if (filter.kind === "priority") return e.priority === filter.value;
  if (filter.kind === "status") return e.status === filter.value;
  return isToday(e.created_at);
}

export interface ExceptionQueueProps {
  /** Cap the visible rows and show a "View all" link to /exceptions instead of the rest. */
  limit?: number;
  /** Pre-filter to one depot (e.g. from a DepotMap dot click); shows a clearable badge. */
  depotId?: number | null;
  onClearDepotFilter?: () => void;
  /** When set, clicking a row calls this instead of linking to the item page (e.g. the Dashboard Item panel). */
  onRowSelect?: (pl: string, depotCode: string) => void;
  selectedKey?: string | null;
  showCheckboxes?: boolean;
  showOfficer?: boolean;
}

export function ExceptionQueue({
  limit,
  depotId,
  onClearDepotFilter,
  onRowSelect,
  selectedKey,
  showCheckboxes = true,
  showOfficer = true,
}: ExceptionQueueProps) {
  const [filter, setFilter] = useState<Filter>({ kind: "all" });
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<Set<number>>(new Set());
  const { data: exceptions, loading, error } = useApi(() => api.exceptions());

  const rows: ExceptionRow[] = useMemo(() => exceptions ?? [], [exceptions]);

  const depotFiltered = useMemo(
    () => (depotId ? rows.filter((e) => e.depot.id === depotId) : rows),
    [rows, depotId],
  );

  const counts = useMemo(
    () => ({
      all: depotFiltered.length,
      critical: depotFiltered.filter((e) => e.priority === "critical").length,
      warning: depotFiltered.filter((e) => e.priority === "warning").length,
      info: depotFiltered.filter((e) => e.priority === "info").length,
      open: depotFiltered.filter((e) => e.status === "open").length,
      in_progress: depotFiltered.filter((e) => e.status === "in_progress").length,
      today: depotFiltered.filter((e) => isToday(e.created_at)).length,
    }),
    [depotFiltered],
  );

  const matched = depotFiltered
    .filter((e) => matchesFilter(e, filter))
    .filter(
      (e) =>
        !search ||
        e.item.pl_number.toLowerCase().includes(search.toLowerCase()) ||
        e.item.description.toLowerCase().includes(search.toLowerCase()),
    );
  const filtered = limit ? matched.slice(0, limit) : matched;
  const truncated = limit ? matched.length > limit : false;

  function toggleRow(id: number) {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function toggleAll() {
    setSelected((prev) => (prev.size === filtered.length ? new Set() : new Set(filtered.map((e) => e.id))));
  }

  return (
    <div className="space-y-4">
      {depotId && (
        <div className="flex items-center gap-2 text-caption text-tertiary">
          <span>Filtered to one depot</span>
          <button type="button" onClick={onClearDepotFilter} className="text-secondary hover:underline">
            Clear ✕
          </button>
        </div>
      )}

      <div className="relative max-w-sm">
        <AppIcon name="search" size="sm" className="absolute left-3 top-1/2 -translate-y-1/2 text-icon-tertiary" />
        <input
          aria-label="Search exceptions by PL number or description"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by PL number or description"
          className="w-full h-9 pl-9 pr-3 rounded-lg bg-action text-body-md text-primary placeholder:text-tertiary outline-none border border-transparent focus-visible:border-active"
        />
      </div>

      <div className="flex gap-2 flex-wrap">
        <FilterChip label="All" active={filter.kind === "all"} count={counts.all} onClick={() => setFilter({ kind: "all" })} />
        <FilterChip
          label="Critical"
          active={filter.kind === "priority" && filter.value === "critical"}
          count={counts.critical}
          onClick={() => setFilter({ kind: "priority", value: "critical" })}
        />
        <FilterChip
          label="Warning"
          active={filter.kind === "priority" && filter.value === "warning"}
          count={counts.warning}
          onClick={() => setFilter({ kind: "priority", value: "warning" })}
        />
        <FilterChip
          label="Info"
          active={filter.kind === "priority" && filter.value === "info"}
          count={counts.info}
          onClick={() => setFilter({ kind: "priority", value: "info" })}
        />
        <FilterChip
          label="Open"
          active={filter.kind === "status" && filter.value === "open"}
          count={counts.open}
          onClick={() => setFilter({ kind: "status", value: "open" })}
        />
        <FilterChip
          label="In progress"
          active={filter.kind === "status" && filter.value === "in_progress"}
          count={counts.in_progress}
          onClick={() => setFilter({ kind: "status", value: "in_progress" })}
        />
        <FilterChip label="Today" active={filter.kind === "today"} count={counts.today} onClick={() => setFilter({ kind: "today" })} />
      </div>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load exceptions" description={error} />
        ) : filtered.length === 0 ? (
          <EmptyState icon="exceptions" title="No exceptions" description="Nothing needs attention right now." />
        ) : (
          <Table>
            <thead>
              <tr>
                {showCheckboxes && (
                  <Th>
                    <input
                      type="checkbox"
                      aria-label="Select all exceptions"
                      checked={selected.size > 0 && selected.size === filtered.length}
                      onChange={toggleAll}
                    />
                  </Th>
                )}
                <Th>Priority</Th>
                <Th>Item</Th>
                <Th>Depot</Th>
                <Th>Reason</Th>
                <Th>Days left</Th>
                {showOfficer && <Th>Officer</Th>}
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((e) => {
                const key = `${e.item.pl_number}:${e.depot.code}`;
                return (
                  <tr
                    key={e.id}
                    onClick={onRowSelect ? () => onRowSelect(e.item.pl_number, e.depot.code) : undefined}
                    className={`hover:bg-action ${onRowSelect ? "cursor-pointer" : ""} ${selectedKey === key ? "bg-action" : ""}`}
                  >
                    {showCheckboxes && (
                      <Td onClick={(ev) => ev.stopPropagation()}>
                        <input
                          type="checkbox"
                          aria-label={`Select ${e.item.pl_number} at ${e.depot.name}`}
                          checked={selected.has(e.id)}
                          onChange={() => toggleRow(e.id)}
                        />
                      </Td>
                    )}
                    <Td>
                      <StatusBadge status={PRIORITY_TO_STATUS[e.priority] ?? "neutral"}>{e.priority}</StatusBadge>
                    </Td>
                    <Td>
                      {onRowSelect ? (
                        `${e.item.pl_number} — ${e.item.description}`
                      ) : (
                        <Link href={`/items/${e.item.pl_number}/${e.depot.code}`} className="hover:underline" onClick={(ev) => ev.stopPropagation()}>
                          {e.item.pl_number} — {e.item.description}
                        </Link>
                      )}
                    </Td>
                    <Td>{e.depot.name}</Td>
                    <Td className="text-tertiary">{e.reason}</Td>
                    <Td className="tabular-nums">{e.days_left}</Td>
                    {showOfficer && <Td className="text-tertiary">{e.officer}</Td>}
                    <Td className="text-tertiary capitalize">{e.status}</Td>
                  </tr>
                );
              })}
            </tbody>
          </Table>
        )}
      </Card>

      {truncated && (
        <Link href="/exceptions" className="text-caption text-tertiary hover:underline">
          View all {matched.length} exceptions →
        </Link>
      )}
    </div>
  );
}
