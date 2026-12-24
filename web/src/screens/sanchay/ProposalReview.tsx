import Link from "next/link";
import { depotName, formatShortDate } from "@/lib/format";
import type { ProposalDetailOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { OptionTiles } from "@/components/sanchay/OptionTiles";
import { DecisionPanel } from "@/components/sanchay/DecisionPanel";
import { CopyReferenceButton } from "@/components/sanchay/CopyReferenceButton";
import { isWithinWindowOf, formatDecisionTime } from "@/lib/time";
import { proposalStatusLabel, proposalStatusTone } from "@/lib/proposalStatus";

const UNDO_WINDOW_MS = 30 * 60 * 1000;

export function ProposalReview({ proposal, previewState }: { proposal: ProposalDetailOut; previewState?: string }) {
  const withinUndoWindow = proposal.decided_at ? isWithinWindowOf(proposal.decided_at, UNDO_WINDOW_MS) : false;
  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-start justify-between">
        <div>
          <Link href="/proposals" className="ts-small text-muted hover:underline">
            Proposals
          </Link>
          <div className="flex items-center gap-2">
            <h1 className="ts-title">Proposal PR-{String(proposal.id).padStart(4, "0")}</h1>
            <Chip tone={proposalStatusTone(proposal.status)}>{proposalStatusLabel(proposal.status)}</Chip>
          </div>
          <p className="text-body mt-1">
            {proposal.description} · PL {proposal.pl_number} · {depotName(proposal.depot_code)} · drafted {formatShortDate(proposal.created_at)}
          </p>
        </div>
        <Link href={`/items/${encodeURIComponent(proposal.pl_number)}/${proposal.depot_code}`} className="btn-secondary">
          Open item
        </Link>
      </div>

      {proposal.decided_at ? (
        <Banner
          tone={proposalStatusTone(proposal.status) === "fail" ? "fail" : "pass"}
          title={`${proposalStatusLabel(proposal.status)} by you ${formatDecisionTime(proposal.decided_at)}`}
          actions={<CopyReferenceButton reference={`PR-${String(proposal.id).padStart(4, "0")}`} />}
        >
          {proposal.decision_reason}
        </Banner>
      ) : null}

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">What is proposed</h2>
            <div className="flex flex-col gap-2 ts-body">
              {proposal.transfer_qty > 0 ? (
                <p>
                  <span className="font-semibold">A:</span> Transfer {proposal.transfer_qty.toLocaleString("en-IN")} from{" "}
                  {depotName(proposal.transfer_from_depot)}
                </p>
              ) : null}
              {proposal.demand_qty > 0 ? (
                <p>
                  <span className="font-semibold">B:</span> Raise a demand for {proposal.demand_qty.toLocaleString("en-IN")}
                </p>
              ) : null}
              {proposal.transfer_qty === 0 && proposal.demand_qty === 0 ? (
                <p className="text-muted">No transfer or demand is sized - the open order already covers this pair.</p>
              ) : null}
            </div>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Options priced by Sankalp</h2>
            <OptionTiles options={proposal.options} />
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Reasons and sources</h2>
            <div className="flex flex-col divide-y divide-line">
              {proposal.reasons.map((r, i) => (
                <div key={i} className="py-2 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <Chip>{r.source}</Chip>
                    <span className="ts-body">{r.text}</span>
                  </div>
                  <Link
                    href={`/items/${encodeURIComponent(proposal.pl_number)}/${proposal.depot_code}?tab=sources`}
                    className="ts-small text-action shrink-0 hover:underline"
                  >
                    Open record
                  </Link>
                </div>
              ))}
            </div>
          </div>

          {proposal.comments.length > 0 ? (
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Comments</h2>
              <div className="flex flex-col gap-3">
                {proposal.comments.map((c, i) => (
                  <div key={i} className="ts-body">
                    <span className="font-semibold">{c.author}</span>{" "}
                    <span className="text-muted ts-small">{formatDecisionTime(c.created_at)}</span>
                    <p className="text-body">{c.text}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </div>

        <div className="flex flex-col gap-4">
          <DecisionPanel proposal={proposal} withinUndoWindow={withinUndoWindow} previewState={previewState} />

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Timeline</h2>
            <div className="flex flex-col gap-3 ts-body">
              <div>
                <div className="font-medium">Proposal drafted</div>
                <div className="text-muted ts-small">{formatShortDate(proposal.created_at)}</div>
              </div>
              {proposal.decided_at ? (
                <div>
                  <div className="font-medium">{proposalStatusLabel(proposal.status)}</div>
                  <div className="text-muted ts-small">
                    {formatDecisionTime(proposal.decided_at)} by {proposal.decided_by}
                  </div>
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber inline-block" />
                  <span>Waiting for your decision</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
