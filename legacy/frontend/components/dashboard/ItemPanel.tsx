"use client";

import Link from "next/link";
import { useState } from "react";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { PanelHeader } from "@/components/ui/Panel";
import { MetricCard } from "@/components/ui/MetricCard";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { RuleBasisChip } from "@/components/ui/RuleBasisChip";
import { NpqBreakdownList } from "@/components/items/NpqBreakdownList";

export interface ItemPanelSelection {
  pl: string;
  depot: string;
}

/** Section 7.2's right-hand Item panel: PL + critical badge, demand/policy/cover
 * metrics, AAC on record vs proposed, and the pending proposal with its
 * Approve/Change/Reject/Open item actions. 300-340px inline; a Drawer below xl. */
export function ItemPanel({ selection }: { selection: ItemPanelSelection | null }) {
  const [refetchToken, setRefetchToken] = useState(0);
  const [decided, setDecided] = useState<Record<number, string>>({});
  const { data: card, loading, error } = useApi(
    () => (selection ? api.itemCard(selection.pl, selection.depot) : Promise.resolve(null)),
    [selection?.pl, selection?.depot, refetchToken],
  );

  if (!selection) {
    return <EmptyState icon="item" title="No item selected" description="Select a row from the exception queue." />;
  }

  if (loading || !card) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-8 w-32" />
        <Skeleton className="h-20 w-full" />
        <Skeleton className="h-20 w-full" />
      </div>
    );
  }

  if (error) {
    return <EmptyState icon="item" title="Not stocked here" description={`${selection.pl} has no record at ${selection.depot}.`} />;
  }

  const coverStatus =
    card.days_left === null ? "neutral" : card.days_left < 60 ? "critical" : card.days_left < 120 ? "warning" : "success";

  async function decide(proposalId: number, decision: "approve" | "change" | "reject") {
    await api.decideProposal(proposalId, decision);
    setDecided((prev) => ({ ...prev, [proposalId]: decision }));
    setRefetchToken((t) => t + 1);
  }

  return (
    <div className="space-y-4">
      <div>
        <p className="text-display-sm font-display text-primary">{card.item.pl_number}</p>
        <p className="text-caption text-tertiary mt-0.5">
          {card.item.description} · {card.depot.name}
        </p>
      </div>

      {card.days_left !== null && (
        <StatusBadge status={coverStatus as "critical" | "warning" | "success" | "neutral"}>
          Cover runs out in {card.days_left} days at {card.depot.name}
        </StatusBadge>
      )}

      <div className="grid grid-cols-1 gap-3">
        <MetricCard
          size="sm"
          label="Demand"
          value={card.forecast ? card.forecast.p50.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—"}
          unit={card.forecast ? "/mo" : undefined}
          sub={card.forecast ? `range ${card.forecast.p10.toFixed(0)}-${card.forecast.p90.toFixed(0)}` : undefined}
        />
        <MetricCard
          size="sm"
          label="Policy"
          value={card.policy ? card.policy.reorder_point.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—"}
          sub={card.policy ? `safety stock ${card.policy.safety_stock.toFixed(0)}` : undefined}
        />
        <MetricCard
          size="sm"
          label="Cover today"
          value={card.on_hand !== null ? card.on_hand.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—"}
          sub={card.days_left !== null ? `${card.days_left} days` : undefined}
        />
      </div>

      {card.policy && (
        <Card>
          <PanelHeader title="AAC on record vs proposed" />
          <div className="flex flex-col gap-3">
            <div>
              <p className="text-label-sm text-tertiary">On record</p>
              <p className="text-display-sm font-display text-primary break-words">
                {(card.aac_on_record ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
              </p>
            </div>
            <div>
              <p className="text-label-sm text-tertiary">Proposed</p>
              <p className="text-display-sm font-display text-success break-words">
                {card.policy.proposed_aac.toLocaleString(undefined, { maximumFractionDigits: 0 })}
              </p>
            </div>
          </div>
          <div className="mt-2">
            <RuleBasisChip ruleIds={card.policy.rule_ids} />
          </div>
        </Card>
      )}

      {card.proposals[0] && (
        <Card>
          <PanelHeader title={`${card.proposals[0].type === "transfer" ? "Transfer" : "Demand"} proposal`} />
          <p className="text-display-sm font-display text-primary break-words">
            {card.proposals[0].qty.toLocaleString(undefined, { maximumFractionDigits: 0 })}
            <span className="font-sans text-caption text-tertiary ml-1">units</span>
          </p>
          <p className="text-caption text-tertiary mt-1">
            Land by {card.proposals[0].land_by}
            {card.proposals[0].source_depot ? ` · from ${card.proposals[0].source_depot.name}` : ""}
          </p>
          <p className="text-caption text-tertiary mt-1">Sources: {card.proposals[0].sources}</p>
          {card.proposals[0].type === "demand" && <NpqBreakdownList breakdown={card.proposals[0].npq_breakdown} />}
          <div className="mt-2">
            <RuleBasisChip ruleIds={card.proposals[0].rule_ids} />
          </div>
          <div className="flex flex-wrap gap-1.5 mt-3">
            <Button
              size="sm"
              variant="primary"
              onClick={() => decide(card.proposals[0].id, "approve")}
              disabled={!!decided[card.proposals[0].id]}
            >
              Approve proposal
            </Button>
            <Button
              size="sm"
              variant="secondary"
              onClick={() => decide(card.proposals[0].id, "change")}
              disabled={!!decided[card.proposals[0].id]}
            >
              Change
            </Button>
            <Button
              size="sm"
              variant="ghost"
              onClick={() => decide(card.proposals[0].id, "reject")}
              disabled={!!decided[card.proposals[0].id]}
            >
              Reject
            </Button>
          </div>
        </Card>
      )}

      <Link href={`/items/${card.item.pl_number}/${card.depot.code}`}>
        <Button variant="secondary" size="sm" className="w-full">
          Open item
        </Button>
      </Link>
    </div>
  );
}
