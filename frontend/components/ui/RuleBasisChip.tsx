"use client";

import { useState } from "react";
import { api, type Rule } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Drawer } from "./Drawer";
import { StatusBadge, type Status } from "./StatusBadge";
import { Skeleton } from "./Skeleton";
import { EmptyState } from "./EmptyState";

const STATUS_BADGE: Record<Rule["status"], { status: Status; label: string }> = {
  official: { status: "success", label: "Official" },
  assumed: { status: "warning", label: "Assumed" },
  to_verify: { status: "neutral", label: "To verify" },
};

/** Small chip next to a policy/proposal value — opens a Drawer with the rule
 * book entries (description, status, source) that produced it. */
export function RuleBasisChip({ ruleIds }: { ruleIds: string[] | undefined }) {
  const [open, setOpen] = useState(false);
  const { data: rules, loading, error } = useApi(() => (open ? api.rules() : Promise.resolve([])), [open]);

  if (!ruleIds || ruleIds.length === 0) return null;
  const matched = (rules ?? []).filter((r) => ruleIds.includes(r.id));

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="inline-flex items-center gap-1 rounded-full px-2 h-6 text-label-sm bg-action text-secondary hover:bg-raised transition-colors duration-150"
      >
        Rule basis
      </button>
      <Drawer open={open} onClose={() => setOpen(false)} title="Rule basis">
        {loading ? (
          <Skeleton className="h-48 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load the rule book" description={error} />
        ) : matched.length === 0 ? (
          <EmptyState icon="rulebook" title="No matching rules" description="Nothing in the rule book matches this id." />
        ) : (
          <div className="space-y-4">
            {matched.map((rule) => {
              const badge = STATUS_BADGE[rule.status];
              return (
                <div key={rule.id} className="space-y-1 pb-4 border-b border-muted last:border-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-body-md text-primary">{rule.id}</span>
                    <StatusBadge status={badge.status}>{badge.label}</StatusBadge>
                  </div>
                  <p className="text-body-md text-tertiary">{rule.description}</p>
                  <p className="text-body-md text-secondary tabular-nums">
                    {String(rule.value)} {rule.unit}
                  </p>
                  {rule.source_url && (
                    <a
                      href={rule.source_url}
                      target="_blank"
                      rel="noopener"
                      className="inline-block text-label-sm text-info hover:underline"
                    >
                      {rule.source_title || "Source"}
                    </a>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </Drawer>
    </>
  );
}
