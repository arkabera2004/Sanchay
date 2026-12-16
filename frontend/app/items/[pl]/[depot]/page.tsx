"use client";

import { use, useState } from "react";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { PanelHeader } from "@/components/ui/Panel";
import { MetricCard } from "@/components/ui/MetricCard";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { SourcesDrawer } from "@/components/items/SourcesDrawer";

export default function ItemDetailPage({ params }: { params: Promise<{ pl: string; depot: string }> }) {
  const { pl, depot } = use(params);
  const [decided, setDecided] = useState<Record<number, string>>({});
  const [sourcesOpen, setSourcesOpen] = useState(false);
  const { data: card, loading, error, refetch } = useApiWithRefetch(() => api.itemCard(pl, depot), [pl, depot]);

  if (loading) {
    return (
      <div className="px-4 py-6 md:p-8">
        <Skeleton className="h-10 w-64 mb-4" />
        <Skeleton className="h-48 w-full" />
      </div>
    );
  }

  if (error || !card) {
    return (
      <div className="px-4 py-6 md:p-8">
        <EmptyState icon="item" title="Not stocked here" description={`${pl} has no record at depot ${depot}.`} />
      </div>
    );
  }

  const coverStatus = card.days_left === null ? "neutral" : card.days_left < 60 ? "critical" : card.days_left < 120 ? "warning" : "success";

  async function decide(proposalId: number, decision: "approve" | "change" | "reject") {
    await api.decideProposal(proposalId, decision);
    setDecided((prev) => ({ ...prev, [proposalId]: decision }));
    refetch();
  }

  return (
    <div className="px-4 py-6 md:p-8 space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-caption text-tertiary">Items / {card.item.pl_number}</p>
          <h1 className="text-display-page font-display text-primary">{card.item.pl_number}</h1>
          <p className="text-body-md text-secondary mt-1">
            {card.item.description} · {card.depot.name} · <span className="capitalize">{card.item.criticality}</span>
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" onClick={() => setSourcesOpen(true)}>
            View sources
          </Button>
          <IllustrativeDataBadge />
        </div>
      </div>

      {card.days_left !== null && (
        <StatusBadge status={coverStatus as "critical" | "warning" | "success" | "neutral"}>
          Cover runs out in {card.days_left} days at {card.depot.name}
        </StatusBadge>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <MetricCard
          label="Demand"
          value={card.forecast ? `${card.forecast.p50.toLocaleString(undefined, { maximumFractionDigits: 0 })}/mo` : "—"}
          sub={card.forecast ? `range ${card.forecast.p10.toFixed(0)}-${card.forecast.p90.toFixed(0)}` : undefined}
        />
        <MetricCard
          label="Policy"
          value={card.policy ? card.policy.reorder_point.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—"}
          sub={card.policy ? `safety stock ${card.policy.safety_stock.toFixed(0)}` : undefined}
        />
        <MetricCard
          label="Cover today"
          value={card.on_hand !== null ? card.on_hand.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—"}
          sub={card.days_left !== null ? `${card.days_left} days` : undefined}
        />
      </div>

      {card.policy && (
        <Card>
          <PanelHeader title="AAC on record vs proposed" />
          <div className="flex items-center gap-6">
            <div>
              <p className="text-label-sm text-tertiary">On record</p>
              <p className="text-display-metric font-display text-primary">{(card.aac_on_record ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
            </div>
            <div>
              <p className="text-label-sm text-tertiary">Proposed</p>
              <p className="text-display-metric font-display text-success">{card.policy.proposed_aac.toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
            </div>
          </div>
          <p className="text-caption text-tertiary mt-2">{card.policy.reason}</p>
        </Card>
      )}

      {card.proposals.map((proposal) => (
        <Card key={proposal.id}>
          <PanelHeader title={`${proposal.type === "transfer" ? "Transfer" : "Demand"} proposal`} hint={proposal.reasons} />
          <p className="text-display-metric font-display text-primary">{proposal.qty.toLocaleString(undefined, { maximumFractionDigits: 0 })} units</p>
          <p className="text-body-md text-tertiary">Land by {proposal.land_by}{proposal.source_depot ? ` · from ${proposal.source_depot.name}` : ""}</p>
          <p className="text-caption text-tertiary mt-1">Sources: {proposal.sources}</p>
          <div className="flex gap-2 mt-4">
            <Button variant="primary" onClick={() => decide(proposal.id, "approve")} disabled={!!decided[proposal.id]}>
              Approve proposal
            </Button>
            <Button variant="secondary" onClick={() => decide(proposal.id, "change")} disabled={!!decided[proposal.id]}>
              Change
            </Button>
            <Button variant="ghost" onClick={() => decide(proposal.id, "reject")} disabled={!!decided[proposal.id]}>
              Reject
            </Button>
            {decided[proposal.id] && <span className="text-caption text-tertiary self-center">Marked {decided[proposal.id]}</span>}
          </div>
        </Card>
      ))}

      <SourcesDrawer open={sourcesOpen} onClose={() => setSourcesOpen(false)} pl={card.item.pl_number} depot={card.depot.code} />
    </div>
  );
}

function useApiWithRefetch<T>(fetcher: () => Promise<T>, deps: unknown[]) {
  const [refetchToken, setRefetchToken] = useState(0);
  const result = useApi(fetcher, [...deps, refetchToken]);
  return { ...result, refetch: () => setRefetchToken((t) => t + 1) };
}
