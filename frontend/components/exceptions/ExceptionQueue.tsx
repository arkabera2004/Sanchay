"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { api, EXCEPTION_ALLOWED_TRANSITIONS, type ExceptionRow } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { FilterChip } from "@/components/ui/FilterChip";
import { StatusBadge, type Status } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { AppIcon } from "@/components/ui/AppIcon";
import { Dropdown } from "@/components/ui/Dropdown";
import { Button } from "@/components/ui/Button";
import { useToast } from "@/components/ui/Toast";

const STATUS_LABEL: Record<string, string> = { open: "Open", in_progress: "In progress", resolved: "Resolved" };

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
  const [refetchToken, setRefetchToken] = useState(0);
  const { data: exceptions, loading, error } = useApi(() => api.exceptions(), [refetchToken]);
  const showToast = useToast();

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

  async function changeStatus(e: ExceptionRow, status: string) {
    try {
      await api.updateException(e.id, status, e.assignee);
      setRefetchToken((t) => t + 1);
    } catch {
      showToast(`Couldn't move ${e.item.pl_number} to ${STATUS_LABEL[status] ?? status}`, "critical");
    }
  }

  async function changeAssignee(e: ExceptionRow, assignee: string) {
    try {
      await api.updateException(e.id, e.status, assignee || null);
      setRefetchToken((t) => t + 1);
    } catch {
      showToast(`Couldn't update assignee for ${e.item.pl_number}`, "critical");
    }
  }

  async function bulkAdvance(status: string) {
    const targets = rows.filter((e) => selected.has(e.id) && EXCEPTION_ALLOWED_TRANSITIONS[e.status]?.includes(status));
    const results = await Promise.allSettled(targets.map((e) => api.updateException(e.id, status, e.assignee)));
    const succeeded = results.filter((r) => r.status === "fulfilled").length;
    showToast(`${succeeded} of ${targets.length} moved to ${STATUS_LABEL[status] ?? status}`, succeeded === targets.length ? "success" : "critical");
    setSelected(new Set());
    setRefetchToken((t) => t + 1);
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

      {showCheckboxes && selected.size > 0 && (
        <div className="flex items-center gap-2 text-caption text-secondary">
          <span>{selected.size} selected</span>
          <Button size="sm" variant="secondary" onClick={() => bulkAdvance("in_progress")}>
            Mark in progress
          </Button>
          <Button size="sm" variant="secondary" onClick={() => bulkAdvance("resolved")}>
            Mark resolved
          </Button>
        </div>
      )}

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
                <Th>Assignee</Th>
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
                    <Td onClick={(ev) => ev.stopPropagation()}>
                      <input
                        aria-label={`Assignee for ${e.item.pl_number}`}
                        defaultValue={e.assignee ?? ""}
                        placeholder="Unassigned"
                        onBlur={(ev) => {
                          if (ev.target.value !== (e.assignee ?? "")) changeAssignee(e, ev.target.value);
                        }}
                        className="w-28 h-7 px-2 rounded-md bg-action text-caption text-primary placeholder:text-quaternary outline-none border border-transparent focus-visible:border-active"
                      />
                    </Td>
                    <Td onClick={(ev) => ev.stopPropagation()}>
                      {EXCEPTION_ALLOWED_TRANSITIONS[e.status]?.length ? (
                        <Dropdown
                          label={STATUS_LABEL[e.status] ?? e.status}
                          value={e.status}
                          onChange={(status) => changeStatus(e, status)}
                          options={[
                            { value: e.status, label: STATUS_LABEL[e.status] ?? e.status },
                            ...EXCEPTION_ALLOWED_TRANSITIONS[e.status].map((s) => ({ value: s, label: STATUS_LABEL[s] ?? s })),
                          ]}
                        />
                      ) : (
                        <span className="text-tertiary capitalize">{e.status}</span>
                      )}
                    </Td>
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
