import Link from "next/link";
import type { ProposalDetailOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { OptionTiles } from "@/components/sanchay/OptionTiles";
import { DecisionPanel } from "@/components/sanchay/DecisionPanel";
import { isWithinWindowOf } from "@/lib/time";

const STATUS_TONE: Record<string, "amber" | "pass" | "fail" | "neutral"> = {
  pending: "amber",
  approved: "pass",
  rejected: "fail",
};

const UNDO_WINDOW_MS = 30 * 60 * 1000;

export function ProposalReview({ proposal }: { proposal: ProposalDetailOut }) {
  const withinUndoWindow = proposal.decided_at ? isWithinWindowOf(proposal.decided_at, UNDO_WINDOW_MS) : false;
  return (
    <div className="flex flex-col gap-5">
      <div>
        <Link href="/proposals" className="text-[12px] text-muted hover:underline">
          Proposals
        </Link>
        <div className="flex items-center gap-2">
          <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Proposal PR-{String(proposal.id).padStart(4, "0")}</h1>
          <Chip tone={STATUS_TONE[proposal.status] ?? "neutral"}>{proposal.status === "pending" ? "Waiting for you" : proposal.status}</Chip>
        </div>
        <p className="text-body mt-1">
          {proposal.description} - PL {proposal.pl_number} - {proposal.depot_code} - drafted {proposal.created_at}
        </p>
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="text-[15px] font-semibold mb-3">What is proposed</h2>
            <div className="flex flex-col gap-2 text-[13px]">
              {proposal.transfer_qty > 0 ? (
                <p>
                  <span className="font-semibold">A:</span> Transfer {proposal.transfer_qty.toLocaleString("en-IN")} from{" "}
                  {proposal.transfer_from_depot}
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
            <h2 className="text-[15px] font-semibold mb-3">Options priced by Sankalp</h2>
            <OptionTiles options={proposal.options} />
          </div>

          <div className="card p-5">
            <h2 className="text-[15px] font-semibold mb-3">Reasons and sources</h2>
            <div className="flex flex-col divide-y divide-line">
              {proposal.reasons.map((r, i) => (
                <div key={i} className="py-2 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <Chip>{r.source}</Chip>
                    <span className="text-[13px]">{r.text}</span>
                  </div>
                  <span className="text-[12px] text-action shrink-0">{r.record_ref}</span>
                </div>
              ))}
            </div>
          </div>

          {proposal.comments.length > 0 ? (
            <div className="card p-5">
              <h2 className="text-[15px] font-semibold mb-3">Comments</h2>
              <div className="flex flex-col gap-3">
                {proposal.comments.map((c, i) => (
                  <div key={i} className="text-[13px]">
                    <span className="font-semibold">{c.author}</span>{" "}
                    <span className="text-muted text-[12px]">{c.created_at}</span>
                    <p className="text-body">{c.text}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </div>

        <div className="flex flex-col gap-4">
          <DecisionPanel proposal={proposal} withinUndoWindow={withinUndoWindow} />

          <div className="card p-5">
            <h2 className="text-[15px] font-semibold mb-3">Timeline</h2>
            <div className="flex flex-col gap-3 text-[13px]">
              <div>
                <div className="font-medium">Proposal drafted</div>
                <div className="text-muted text-[12px]">{proposal.created_at}</div>
              </div>
              {proposal.decided_at ? (
                <div>
                  <div className="font-medium capitalize">{proposal.status}</div>
                  <div className="text-muted text-[12px]">
                    {proposal.decided_at} by {proposal.decided_by}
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
