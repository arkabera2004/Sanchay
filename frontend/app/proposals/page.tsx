"use client";

import { useState } from "react";
import Link from "next/link";
import { api, type Proposal, type Settings } from "@/lib/api";
import { AppIcon } from "@/components/ui/AppIcon";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { IconButton } from "@/components/ui/IconButton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { Tooltip } from "@/components/ui/Tooltip";
import { useToast } from "@/components/ui/Toast";
import { Drawer } from "@/components/ui/Drawer";

function statusTone(status: string) {
  if (status === "approved") return "success" as const;
  if (status === "rejected") return "critical" as const;
  if (status === "changed") return "warning" as const;
  return "neutral" as const;
}

/** Groups consecutive proposals for the same item/depot so the item cell isn't repeated. */
function groupByItemDepot(proposals: Proposal[]): { key: string; rows: Proposal[] }[] {
  const groups = new Map<string, Proposal[]>();
  for (const p of proposals) {
    const key = `${p.item.pl_number}|${p.depot.code}`;
    const rows = groups.get(key) ?? [];
    rows.push(p);
    groups.set(key, rows);
  }
  return [...groups.entries()].map(([key, rows]) => ({ key, rows }));
}

export default function ProposalsPage() {
  const { data: proposals, loading, error, bumpToken } = useProposalsList();
  const { data: settings } = useApi(() => api.settings(), []);
  const showToast = useToast();
  const [changing, setChanging] = useState<Proposal | null>(null);
  const [details, setDetails] = useState<Proposal | null>(null);

  async function decide(proposal: Proposal, decision: "approve" | "reject") {
    try {
      await api.decideProposal(proposal.id, decision);
      showToast(`${proposal.item.pl_number} ${decision}d`, "success");
      bumpToken();
    } catch {
      showToast(`Couldn't ${decision} ${proposal.item.pl_number}`, "critical");
    }
  }

  async function submitChange(proposal: Proposal, qty: number, landBy: string) {
    try {
      await api.decideProposal(proposal.id, "change", { qty, land_by: landBy });
      showToast(`${proposal.item.pl_number} changed`, "success");
      setChanging(null);
      bumpToken();
    } catch {
      showToast(`Couldn't change ${proposal.item.pl_number}`, "critical");
    }
  }

  const groups = proposals ? groupByItemDepot(proposals) : [];

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Proposals</h1>
        <div className="flex items-center gap-2">
          <a
            href={api.proposalsCsvUrl()}
            download
            className="inline-flex items-center justify-center gap-2 rounded-lg h-8 px-3 text-label-sm font-medium bg-action text-primary hover:bg-raised transition-colors duration-150 whitespace-nowrap"
          >
            <AppIcon name="download" size="sm" />
            Export CSV
          </a>
          <IllustrativeDataBadge />
        </div>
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
              {groups.map((group) =>
                group.rows.map((p, idx) => (
                  <tr key={p.id} className="hover:bg-action">
                    {idx === 0 && (
                      <Td rowSpan={group.rows.length} className="align-top">
                        <Link href={`/items/${p.item.pl_number}/${p.depot.code}`} className="hover:underline">
                          {p.item.pl_number} @ {p.depot.code}
                        </Link>
                      </Td>
                    )}
                    <Td className="capitalize">{p.type}</Td>
                    <Td className="tabular-nums">{p.qty.toLocaleString()}</Td>
                    <Td className="tabular-nums text-tertiary">{p.land_by}</Td>
                    <Td>
                      <StatusBadge status={statusTone(p.status)}>{p.status}</StatusBadge>
                    </Td>
                    <Td>
                      <div className="flex items-center gap-1.5">
                        <Tooltip label="Reasons, sources, draft demand">
                          <IconButton icon="info" label="Details" variant="ghost" onClick={() => setDetails(p)} />
                        </Tooltip>
                        {p.status === "pending" ? (
                          <>
                            <Button size="sm" variant="primary" onClick={() => decide(p, "approve")}>
                              Approve
                            </Button>
                            <Button size="sm" variant="secondary" onClick={() => setChanging(p)}>
                              Change
                            </Button>
                            <Button size="sm" variant="ghost" onClick={() => decide(p, "reject")}>
                              Reject
                            </Button>
                          </>
                        ) : (
                          <Tooltip label="Phase 2: write-back to iMMS">
                            <span className="text-caption text-quaternary">decided</span>
                          </Tooltip>
                        )}
                      </div>
                    </Td>
                  </tr>
                )),
              )}
            </tbody>
          </Table>
        )}
      </Card>

      <ChangeDrawer proposal={changing} onClose={() => setChanging(null)} onSubmit={submitChange} />
      <DetailsDrawer proposal={details} onClose={() => setDetails(null)} settings={settings} />
    </div>
  );
}

function ChangeDrawer({
  proposal,
  onClose,
  onSubmit,
}: {
  proposal: Proposal | null;
  onClose: () => void;
  onSubmit: (proposal: Proposal, qty: number, landBy: string) => void;
}) {
  const [qty, setQty] = useState("");
  const [landBy, setLandBy] = useState("");

  return (
    <Drawer open={!!proposal} onClose={onClose} title={proposal ? `Change ${proposal.item.pl_number}` : undefined}>
      {proposal && (
        <form
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault();
            onSubmit(proposal, qty ? Number(qty) : proposal.qty, landBy || proposal.land_by);
          }}
        >
          <label className="block space-y-1">
            <span className="text-label-sm text-secondary">Quantity</span>
            <input
              type="number"
              min={1}
              placeholder={String(proposal.qty)}
              value={qty}
              onChange={(e) => setQty(e.target.value)}
              className="w-full h-9 px-3 rounded-lg bg-action text-body-md text-primary outline-none border border-transparent focus-visible:border-active"
            />
          </label>
          <label className="block space-y-1">
            <span className="text-label-sm text-secondary">Land by</span>
            <input
              type="date"
              value={landBy}
              onChange={(e) => setLandBy(e.target.value)}
              className="w-full h-9 px-3 rounded-lg bg-action text-body-md text-primary outline-none border border-transparent focus-visible:border-active"
            />
          </label>
          <Button type="submit" variant="primary">
            Save change
          </Button>
        </form>
      )}
    </Drawer>
  );
}

function DetailsDrawer({
  proposal,
  onClose,
  settings,
}: {
  proposal: Proposal | null;
  onClose: () => void;
  settings: Settings | null | undefined;
}) {
  const canDraft = proposal?.type === "demand" && proposal.status === "approved" && settings?.demand_proposal_write_enabled;

  return (
    <Drawer open={!!proposal} onClose={onClose} title={proposal ? `${proposal.item.pl_number} @ ${proposal.depot.code}` : undefined}>
      {proposal && (
        <div className="space-y-4">
          <div>
            <h3 className="text-label-sm text-tertiary mb-1">Reasons</h3>
            <p className="text-body-md text-primary">{proposal.reasons}</p>
          </div>
          <div>
            <h3 className="text-label-sm text-tertiary mb-1">Sources</h3>
            <p className="text-body-md text-primary">{proposal.sources}</p>
          </div>
          {proposal.scenarios?.options && proposal.scenarios.options.length > 0 && (
            <div>
              <h3 className="text-label-sm text-tertiary mb-1">Scenarios</h3>
              <ul className="space-y-1">
                {proposal.scenarios.options.map((o) => (
                  <li key={o.option} className="text-body-sm text-secondary">
                    {o.option}: {o.qty.toLocaleString()} units, ₹{o.cost.toLocaleString()}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {proposal.type === "demand" && proposal.status === "approved" && (
            <Tooltip label={canDraft ? "Download the write-back CSV" : "Disabled: DEMAND_PROPOSAL_WRITE_ENABLED is off"}>
              {canDraft ? (
                <a href={api.draftDemandCsvUrl(proposal.id)} download>
                  <Button variant="secondary">Draft demand CSV</Button>
                </a>
              ) : (
                <Button variant="secondary" disabled>
                  Draft demand CSV
                </Button>
              )}
            </Tooltip>
          )}
        </div>
      )}
    </Drawer>
  );
}

function useProposalsList() {
  const [refetchToken, setRefetchToken] = useState(0);
  const { data, loading, error } = useApi(() => api.proposals(), [refetchToken]);
  return { data, loading, error, refetchToken, bumpToken: () => setRefetchToken((t) => t + 1) };
}
