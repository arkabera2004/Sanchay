"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { FilterChip } from "@/components/ui/FilterChip";
import { StatusBadge, type Status } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { SegmentBar } from "@/components/ui/SegmentBar";
import { Drawer } from "@/components/ui/Drawer";
import { DepotMap } from "@/components/dashboard/DepotMap";
import { ItemPanel, type ItemPanelSelection } from "@/components/dashboard/ItemPanel";

const PRIORITY_TO_STATUS: Record<string, Status> = { critical: "critical", warning: "warning", info: "info" };

// Section 3.5's golden example — the Item panel's default selection.
const DEFAULT_SELECTION: ItemPanelSelection = { pl: "PL-00231", depot: "DPO-WAG-01" };

export default function DashboardPage() {
  const [priorityFilter, setPriorityFilter] = useState<string | null>(null);
  const [selection, setSelection] = useState<ItemPanelSelection>(DEFAULT_SELECTION);
  const [drawerOpen, setDrawerOpen] = useState(false);

  function selectRow(pl: string, depot: string) {
    setSelection({ pl, depot });
    setDrawerOpen(true);
  }

  const { data: summary, loading: summaryLoading, error: summaryError } = useApi(() => api.summary());
  const { data: depots } = useApi(() => api.depots());
  const { data: exceptions, loading: exceptionsLoading } = useApi(
    () => api.exceptions(priorityFilter ? { priority: priorityFilter } : {}),
    [priorityFilter],
  );
  const { data: runs } = useApi(() => api.runs());

  if (summaryError) {
    return (
      <div className="px-4 py-6 md:p-8">
        <EmptyState icon="info" title="Couldn't reach the API" description={summaryError} />
      </div>
    );
  }

  return (
    <div className="flex h-full">
      <div className="flex-1 min-w-0 overflow-y-auto px-4 py-6 md:p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-caption text-tertiary">Home / Dashboard</p>
          <h1 className="text-display-page font-display text-primary">Dashboard</h1>
        </div>
        <IllustrativeDataBadge />
      </div>

      <div className="relative h-56">
        <DepotMap depots={depots ?? []} exceptions={exceptions ?? []} />
        <Card className="absolute top-4 left-4 w-64">
          {summaryLoading || !summary ? (
            <Skeleton className="h-16 w-full" />
          ) : (
            <>
              <p className="text-label-sm text-tertiary">Cover Health</p>
              <p className="text-display-metric font-display text-primary mt-1">
                {summary.cover_health_pct}
                <span className="font-sans">%</span>
              </p>
              <div className="mt-3">
                <SegmentBar
                  segments={[
                    { value: summary.healthy_count, className: "bg-status-success" },
                    { value: summary.warning_count, className: "bg-status-warning" },
                    { value: summary.critical_count, className: "bg-status-critical" },
                  ]}
                />
              </div>
              <div className="flex gap-3 mt-2 text-caption text-tertiary">
                <span>Healthy {summary.healthy_count}</span>
                <span>Warning {summary.warning_count}</span>
                <span>Critical {summary.critical_count}</span>
              </div>
              <Link href="/items">
                <Button variant="secondary" size="sm" className="mt-3 w-full">
                  See all items
                </Button>
              </Link>
            </>
          )}
        </Card>
      </div>

      <Card>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-heading-md text-primary">Exception Queue ({exceptions?.length ?? 0})</h2>
        </div>
        <div className="flex gap-2 mb-4">
          <FilterChip label="All" active={priorityFilter === null} onClick={() => setPriorityFilter(null)} />
          <FilterChip label="Critical" active={priorityFilter === "critical"} onClick={() => setPriorityFilter("critical")} />
          <FilterChip label="Warning" active={priorityFilter === "warning"} onClick={() => setPriorityFilter("warning")} />
          <FilterChip label="Info" active={priorityFilter === "info"} onClick={() => setPriorityFilter("info")} />
        </div>

        {exceptionsLoading ? (
          <Skeleton className="h-32 w-full" />
        ) : !exceptions || exceptions.length === 0 ? (
          <EmptyState icon="exceptions" title="No exceptions" description="Nothing needs attention right now." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>Priority</Th>
                <Th>Item</Th>
                <Th>Depot</Th>
                <Th>Reason</Th>
                <Th>Days left</Th>
              </tr>
            </thead>
            <tbody>
              {exceptions.map((e) => (
                <tr
                  key={e.id}
                  onClick={() => selectRow(e.item.pl_number, e.depot.code)}
                  className={`cursor-pointer hover:bg-action ${
                    selection.pl === e.item.pl_number && selection.depot === e.depot.code ? "bg-action" : ""
                  }`}
                >
                  <Td>
                    <StatusBadge status={PRIORITY_TO_STATUS[e.priority] ?? "neutral"}>{e.priority}</StatusBadge>
                  </Td>
                  <Td>
                    {e.item.pl_number} — {e.item.description}
                  </Td>
                  <Td>{e.depot.name}</Td>
                  <Td className="text-tertiary">{e.reason}</Td>
                  <Td className="tabular-nums">{e.days_left}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}
      </Card>

      <Card>
        <h2 className="text-heading-md text-primary mb-3">Recent agent activity</h2>
        {!runs || runs.length === 0 ? (
          <EmptyState icon="runs" title="No runs yet" description="Trigger a weekly or daily run from Agent runs." />
        ) : (
          <ul className="space-y-2">
            {runs.slice(0, 5).map((run) => (
              <li key={run.run_id} className="flex items-center justify-between text-body-md">
                <span className="text-secondary">
                  {run.trigger} run · {new Date(run.started_at).toLocaleString()}
                </span>
                <Link href="/runs" className="text-tertiary hover:underline text-caption">
                  {run.agents.length} agents →
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Card>
      </div>

      <aside className="hidden xl:block w-[320px] shrink-0 border-l border-muted overflow-y-auto p-5">
        <ItemPanel selection={selection} />
      </aside>

      <div className="xl:hidden">
        <Drawer open={drawerOpen} onClose={() => setDrawerOpen(false)} title="Item panel">
          <ItemPanel selection={selection} />
        </Drawer>
      </div>
    </div>
  );
}
