"use client";

import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { StatusBadge, type Status } from "@/components/ui/StatusBadge";
import type { Rule } from "@/lib/api";

const STATUS_BADGE: Record<Rule["status"], { status: Status; label: string }> = {
  official: { status: "success", label: "Official" },
  assumed: { status: "warning", label: "Assumed" },
  to_verify: { status: "neutral", label: "To verify" },
};

export default function RuleBookPage() {
  const { data: rules, loading, error } = useApi(() => api.rules());

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Rule book</h1>
        <IllustrativeDataBadge />
      </div>
      <p className="text-body-md text-tertiary max-w-2xl">
        Every policy constant the agents use — coverage periods, caps, safety-stock rules — comes from here, not from
        hardcoded numbers in the code. Each one is either confirmed against a real SECR/ECR source, an explicit
        assumption, or still pending verification.
      </p>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load the rule book" description={error} />
        ) : !rules || rules.length === 0 ? (
          <EmptyState icon="rulebook" title="No rules" description="The rule book is empty." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>Rule</Th>
                <Th>Value</Th>
                <Th>Status</Th>
                <Th>Source</Th>
              </tr>
            </thead>
            <tbody>
              {rules.map((rule) => {
                const badge = STATUS_BADGE[rule.status];
                return (
                  <tr key={rule.id} className="hover:bg-action align-top">
                    <Td>
                      <div className="text-primary">{rule.id}</div>
                      <div className="text-label-sm text-tertiary max-w-md">{rule.description}</div>
                    </Td>
                    <Td className="tabular-nums text-secondary whitespace-nowrap">
                      {String(rule.value)} {rule.unit}
                    </Td>
                    <Td>
                      <StatusBadge status={badge.status}>{badge.label}</StatusBadge>
                    </Td>
                    <Td>
                      {rule.source_url ? (
                        <a
                          href={rule.source_url}
                          target="_blank"
                          rel="noopener"
                          className="text-info hover:underline"
                        >
                          {rule.source_title || "Source"}
                        </a>
                      ) : (
                        <span className="text-tertiary">—</span>
                      )}
                    </Td>
                  </tr>
                );
              })}
            </tbody>
          </Table>
        )}
      </Card>
    </div>
  );
}
