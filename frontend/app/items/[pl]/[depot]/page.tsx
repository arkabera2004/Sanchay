"use client";

import { use, useState } from "react";
import { useRouter } from "next/navigation";
import { api, type ForecastOut } from "@/lib/api";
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
import { Dropdown } from "@/components/ui/Dropdown";
import { RuleBasisChip } from "@/components/ui/RuleBasisChip";
import { ForecastHorizonChart } from "@/components/items/ForecastHorizonChart";
import { NpqBreakdownList } from "@/components/items/NpqBreakdownList";

/** p10-p90 band with a p50 marker, as a plain CSS bar — no charting library. */
function ForecastBand({ forecast }: { forecast: ForecastOut }) {
  const span = forecast.p90 - forecast.p10 || 1;
  const p50Position = ((forecast.p50 - forecast.p10) / span) * 100;
  return (
    <div className="mt-2 space-y-1">
      <div className="relative h-1.5 w-full rounded-full bg-action">
        <div className="absolute inset-y-0 left-0 right-0 rounded-full bg-[var(--action-primary-default)] opacity-30" />
        <div
          className="absolute top-1/2 h-3 w-0.5 -translate-y-1/2 bg-[var(--action-primary-default)]"
          style={{ left: `${p50Position}%` }}
        />
      </div>
      <div className="flex justify-between text-caption text-tertiary">
        <span>{forecast.p10.toFixed(0)}</span>
        <span>{forecast.p90.toFixed(0)}</span>
      </div>
    </div>
  );
}

export default function ItemDetailPage({ params }: { params: Promise<{ pl: string; depot: string }> }) {
  const { pl, depot } = use(params);
  const router = useRouter();
  const [decided, setDecided] = useState<Record<number, string>>({});
  const [sourcesOpen, setSourcesOpen] = useState(false);
  const { data: card, loading, error, refetch } = useApiWithRefetch(() => api.itemCard(pl, depot), [pl, depot]);
  const { data: depots } = useApi(() => api.depotsForItem(pl), [pl]);
  const { data: horizon } = useApi(() => api.forecastHorizon(pl, depot), [pl, depot]);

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
      <div className="flex items-start justify-between flex-wrap gap-3">
        <div>
          <p className="text-caption text-tertiary">Items / {card.item.pl_number}</p>
          <h1 className="text-display-page font-display text-primary">{card.item.pl_number}</h1>
          <p className="text-body-md text-secondary mt-1">
            {card.item.description} · {card.depot.name} · <span className="capitalize">{card.item.criticality}</span>
          </p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          {depots && depots.length > 1 && (
            <Dropdown
              label="Depot"
              value={card.depot.code}
              onChange={(code) => router.push(`/items/${pl}/${code}`)}
              options={depots.map((d) => ({ value: d.depot.code, label: `${d.depot.name} (${d.status})` }))}
            />
          )}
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
        {card.forecast ? (
          <Card>
            <p className="text-label-sm text-tertiary">Demand</p>
            <p className="text-display-metric font-display text-primary mt-1 break-words">
              {card.forecast.p50.toLocaleString(undefined, { maximumFractionDigits: 0 })}
              <span className="font-sans text-caption text-tertiary ml-1">/mo</span>
            </p>
            <ForecastBand forecast={card.forecast} />
          </Card>
        ) : (
          <MetricCard label="Demand" value="—" />
        )}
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

      {horizon && (
        <Card>
          <PanelHeader title="12-month forecast" hint={`Winning model: ${horizon.model}`} />
          <ForecastHorizonChart horizon={horizon} />
        </Card>
      )}

      {card.policy && (
        <Card>
          <PanelHeader title="AAC on record vs proposed" />
          <div className="flex items-center gap-6 flex-wrap">
            <div>
              <p className="text-label-sm text-tertiary">On record</p>
              <p className="text-display-metric font-display text-primary break-words">{(card.aac_on_record ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
            </div>
            <div>
              <p className="text-label-sm text-tertiary">Proposed</p>
              <p className="text-display-metric font-display text-success break-words">{card.policy.proposed_aac.toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
            </div>
          </div>
          <p className="text-caption text-tertiary mt-2">{card.policy.reason}</p>
          <div className="mt-2">
            <RuleBasisChip ruleIds={card.policy.rule_ids} />
          </div>
        </Card>
      )}

      {card.proposals.map((proposal) => (
        <Card key={proposal.id}>
          <PanelHeader title={`${proposal.type === "transfer" ? "Transfer" : "Demand"} proposal`} hint={proposal.reasons} />
          <p className="text-display-metric font-display text-primary">{proposal.qty.toLocaleString(undefined, { maximumFractionDigits: 0 })} units</p>
          <p className="text-body-md text-tertiary">Land by {proposal.land_by}{proposal.source_depot ? ` · from ${proposal.source_depot.name}` : ""}</p>
          <p className="text-caption text-tertiary mt-1">Sources: {proposal.sources}</p>
          {proposal.type === "demand" && <NpqBreakdownList breakdown={proposal.npq_breakdown} />}
          <div className="mt-2">
            <RuleBasisChip ruleIds={proposal.rule_ids} />
          </div>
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
