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

/** What each agent hands to the next — static, since the pipeline shape doesn't change run to run. */
const HANDOFFS: Record<string, string> = {
  "Agent 01": "demand history, item/depot model",
  "Agent 02": "classified demand series",
  "Agent 03": "forecasts (p10/p50/p90)",
  "Agent 04": "policy (safety stock, reorder point)",
  "Agent 05": "exceptions (below reorder point)",
};

function Connector({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-3 pl-4" aria-hidden="true">
      <svg width="16" height="32" viewBox="0 0 16 32" className="text-icon-tertiary shrink-0">
        <line x1="8" y1="0" x2="8" y2="24" stroke="currentColor" strokeWidth="1.5" />
        <path d="M3 20 L8 28 L13 20" fill="none" stroke="currentColor" strokeWidth="1.5" />
      </svg>
      <span className="text-caption text-tertiary">{label}</span>
    </div>
  );
}

function BranchConnector() {
  return (
    <div className="flex items-center gap-6 pl-4" aria-hidden="true">
      <svg width="80" height="36" viewBox="0 0 80 36" className="text-icon-tertiary shrink-0">
        <line x1="8" y1="0" x2="8" y2="12" stroke="currentColor" strokeWidth="1.5" />
        <path d="M8 12 Q8 20 20 20 L60 20" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M8 12 Q8 28 20 28 L60 28" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M56 16 L64 20 L56 24" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M56 24 L64 28 L56 32" fill="none" stroke="currentColor" strokeWidth="1.5" />
      </svg>
      <div className="flex flex-col gap-1 text-caption text-tertiary">
        <span>Transfer proposals</span>
        <span>Demand proposals</span>
      </div>
    </div>
  );
}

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
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Agent runs</h1>
        <div className="flex gap-2 flex-wrap">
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
          <div className="space-y-1">
            {[...byAgent.entries()].map(([agent, agentNodes], idx, arr) => (
              <div key={agent}>
                <div>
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
                {idx < arr.length - 1 && <Connector label={HANDOFFS[agent] ?? ""} />}
                {agent === "Agent 06" && <BranchConnector />}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
