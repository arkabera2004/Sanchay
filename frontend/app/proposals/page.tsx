"use client";

import { useState } from "react";
import Link from "next/link";
import { api, type Proposal } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { Tooltip } from "@/components/ui/Tooltip";
import { useToast } from "@/components/ui/Toast";

function statusTone(status: string) {
  if (status === "approved") return "success" as const;
  if (status === "rejected") return "critical" as const;
  if (status === "changed") return "warning" as const;
  return "neutral" as const;
}

export default function ProposalsPage() {
  const { data: proposals, loading, error, bumpToken } = useProposalsList();
  const showToast = useToast();

  async function decide(proposal: Proposal, decision: "approve" | "change" | "reject") {
    try {
      await api.decideProposal(proposal.id, decision);
      showToast(`${proposal.item.pl_number} ${decision}d`, "success");
      bumpToken();
    } catch {
      showToast(`Couldn't ${decision} ${proposal.item.pl_number}`, "critical");
    }
  }

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Proposals</h1>
        <IllustrativeDataBadge />
      </div>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load proposals" description={error} />
        ) : !proposals || proposals.length === 0 ? (
          <EmptyState icon="proposals" title="No proposals" description="Run the weekly pipeline to generate proposals." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>Item</Th>
                <Th>Type</Th>
                <Th>Qty</Th>
                <Th>Land by</Th>
                <Th>Status</Th>
                <Th>Actions</Th>
              </tr>
            </thead>
            <tbody>
              {proposals.map((p) => (
                <tr key={p.id} className="hover:bg-action">
                  <Td>
                    <Link href={`/items/${p.item.pl_number}/${p.depot.code}`} className="hover:underline">
                      {p.item.pl_number} @ {p.depot.code}
                    </Link>
                  </Td>
                  <Td className="capitalize">{p.type}</Td>
                  <Td className="tabular-nums">{p.qty.toLocaleString()}</Td>
                  <Td className="tabular-nums text-tertiary">{p.land_by}</Td>
                  <Td>
                    <StatusBadge status={statusTone(p.status)}>{p.status}</StatusBadge>
                  </Td>
                  <Td>
                    {p.status === "pending" ? (
                      <div className="flex gap-1.5">
                        <Button size="sm" variant="primary" onClick={() => decide(p, "approve")}>
                          Approve
                        </Button>
                        <Button size="sm" variant="secondary" onClick={() => decide(p, "change")}>
                          Change
                        </Button>
                        <Button size="sm" variant="ghost" onClick={() => decide(p, "reject")}>
                          Reject
                        </Button>
                      </div>
                    ) : (
                      <Tooltip label="Phase 2: write-back to iMMS">
                        <span className="text-caption text-quaternary">decided</span>
                      </Tooltip>
                    )}
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}
      </Card>
    </div>
  );
}

function useProposalsList() {
  const [refetchToken, setRefetchToken] = useState(0);
  const { data, loading, error } = useApi(() => api.proposals(), [refetchToken]);
  return { data, loading, error, refetchToken, bumpToken: () => setRefetchToken((t) => t + 1) };
}
