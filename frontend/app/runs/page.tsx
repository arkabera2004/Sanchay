"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";

export default function RunsPage() {
  const [refetchToken, setRefetchToken] = useState(0);
  const [selectedRunId, setSelectedRunId] = useState<string | null>(null);
  const [triggering, setTriggering] = useState<"weekly" | "daily" | null>(null);

  const { data: runs, loading } = useApi(() => api.runs(), [refetchToken]);
  const activeRunId = selectedRunId ?? runs?.[0]?.run_id ?? null;
  const { data: nodes, loading: nodesLoading } = useApi(
    () => (activeRunId ? api.runDetail(activeRunId) : Promise.resolve([])),
    [activeRunId],
  );

  async function trigger(kind: "weekly" | "daily") {
    setTriggering(kind);
    try {
      const { run_id } = kind === "weekly" ? await api.triggerWeekly() : await api.triggerDaily();
      setSelectedRunId(run_id);
      setRefetchToken((t) => t + 1);
    } finally {
      setTriggering(null);
    }
  }

  const byAgent = new Map<string, typeof nodes>();
  for (const n of nodes ?? []) {
    byAgent.set(n.agent, [...(byAgent.get(n.agent) ?? []), n]);
  }

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Agent runs</h1>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => trigger("weekly")} disabled={triggering !== null}>
            {triggering === "weekly" ? "Running…" : "Run weekly"}
          </Button>
          <Button variant="secondary" onClick={() => trigger("daily")} disabled={triggering !== null}>
            {triggering === "daily" ? "Running…" : "Run daily"}
          </Button>
          <IllustrativeDataBadge />
        </div>
      </div>

      <Card>
        <h2 className="text-heading-sm text-primary mb-3">Recent runs</h2>
        {loading ? (
          <Skeleton className="h-16 w-full" />
        ) : !runs || runs.length === 0 ? (
          <EmptyState icon="runs" title="No runs yet" description="Trigger a weekly or daily run above." />
        ) : (
          <div className="flex gap-2 flex-wrap">
            {runs.map((run) => (
              <button
                key={run.run_id}
                onClick={() => setSelectedRunId(run.run_id)}
                className={`rounded-lg px-3 py-2 text-left text-caption border ${
                  run.run_id === activeRunId ? "border-active bg-action" : "border-muted hover:bg-action"
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className="text-secondary capitalize">{run.trigger}</span>
                  <StatusBadge status={run.status === "success" ? "success" : run.status === "failed" ? "critical" : "info"}>
                    {run.status}
                  </StatusBadge>
                </div>
                <div className="text-tertiary">{new Date(run.started_at).toLocaleString()}</div>
                {run.duration_seconds !== null && <div className="text-tertiary">{run.duration_seconds.toFixed(1)}s</div>}
              </button>
            ))}
          </div>
        )}
      </Card>

      <Card>
        <h2 className="text-heading-sm text-primary mb-3">Node graph</h2>
        {nodesLoading ? (
          <Skeleton className="h-64 w-full" />
        ) : !nodes || nodes.length === 0 ? (
          <EmptyState icon="runs" title="No node data" description="Select a run above." />
        ) : (
          <div className="space-y-4">
            {[...byAgent.entries()].map(([agent, agentNodes]) => (
              <div key={agent}>
                <p className="text-label-md text-secondary mb-2">{agent}</p>
                <div className="flex gap-2 flex-wrap">
                  {agentNodes?.map((n) => (
                    <div
                      key={n.id}
                      className={`rounded-lg border px-3 py-2 min-w-[160px] ${
                        n.status === "failed" ? "border-error bg-raised" : "border-muted bg-raised"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-caption text-secondary">{n.node}</span>
                        <StatusBadge status={n.status === "success" ? "success" : n.status === "failed" ? "critical" : "info"}>
                          {n.status}
                        </StatusBadge>
                      </div>
                      <p className="text-caption text-tertiary mt-1">
                        {n.rows_in} in → {n.rows_out} out
                      </p>
                      {n.status === "failed" && n.notes && <p className="text-caption text-error mt-1">{n.notes}</p>}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
