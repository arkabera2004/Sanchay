"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import type { ProposalDetailOut } from "@/lib/api";
import { commentOnProposal, decideProposal, saveProposalDraft, undoProposal } from "@/lib/actions";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { ReasonDialog } from "@/components/ui/ReasonDialog";
import { Banner } from "@/components/ui/Banner";
import { depotName, formatMoneyIndian } from "@/lib/format";

export function DecisionPanel({
  proposal,
  withinUndoWindow,
  previewState,
}: {
  proposal: ProposalDetailOut;
  withinUndoWindow: boolean;
  previewState?: string;
}) {
  const router = useRouter();
  const [transferQty, setTransferQty] = useState(proposal.transfer_qty);
  const [demandQty, setDemandQty] = useState(proposal.demand_qty);
  const [note, setNote] = useState("");
  const [showApprove, setShowApprove] = useState(previewState === "s09");
  const [showReject, setShowReject] = useState(previewState === "s11");
  const [toast, setToast] = useState<string | null>(
    previewState === "s10" ? `Proposal PR-${String(proposal.id).padStart(4, "0")} approved` : null,
  );
  const [toastIsError, setToastIsError] = useState(false);
  const [draftSaved, setDraftSaved] = useState(false);
  const [draftError, setDraftError] = useState<string | null>(null);
  const [lastSaved, setLastSaved] = useState({ transferQty: proposal.transfer_qty, demandQty: proposal.demand_qty });

  async function saveDraftOnBlur(nextTransferQty: number, nextDemandQty: number) {
    if (nextTransferQty === lastSaved.transferQty && nextDemandQty === lastSaved.demandQty) return;
    try {
      await saveProposalDraft(proposal.id, nextTransferQty, nextDemandQty);
      setLastSaved({ transferQty: nextTransferQty, demandQty: nextDemandQty });
      setDraftError(null);
      setDraftSaved(true);
      setTimeout(() => setDraftSaved(false), 2000);
    } catch {
      setDraftError("Not saved - must be a multiple of the item's pack size");
    }
  }

  function flash(msg: string, isError = false) {
    setToast(msg);
    setToastIsError(isError);
    setTimeout(() => setToast(null), 4000);
  }

  async function refresh() {
    router.refresh();
  }

  /** A failed decide/undo/comment call (a transient lock, a rights
   * check that changed under you, ...) must never look like nothing
   * happened - D3's button audit found Undo doing exactly that when
   * the backend call failed, since nothing here ever caught the
   * rejected promise. */
  async function runOrFlashError(action: () => Promise<void>, successMessage: string) {
    try {
      await action();
      flash(successMessage);
    } catch {
      flash("Something went wrong - please try again", true);
    }
  }

  if (!proposal.rights.can_decide) {
    return (
      <div className="flex flex-col gap-3">
        <Banner tone="neutral" title="You can view this proposal">
          {proposal.rights.reason.charAt(0).toUpperCase() + proposal.rights.reason.slice(1)}.
        </Banner>
        <div className="card p-5 flex flex-col gap-3">
          <h2 className="ts-section font-semibold">Decision</h2>
          <label className="ts-small text-muted">
            Transfer quantity
            <input
              type="number"
              disabled
              value={proposal.transfer_qty}
              className="mt-1 w-full h-8 px-2 rounded-md border border-line ts-body bg-surface-2 text-muted"
            />
          </label>
          <label className="ts-small text-muted">
            Demand quantity
            <input
              type="number"
              disabled
              value={proposal.demand_qty}
              className="mt-1 w-full h-8 px-2 rounded-md border border-line ts-body bg-surface-2 text-muted"
            />
          </label>
          <button className="btn-primary opacity-40 cursor-not-allowed" disabled>
            Approve
          </button>
          <p className="ts-small text-muted">Ask the stores officer for {depotName(proposal.depot_code)}, or request access from the controlling officer.</p>
        </div>
        <CommentBox proposalId={proposal.id} onSent={refresh} />
      </div>
    );
  }

  if (proposal.status !== "pending") {
    const withinUndo = withinUndoWindow;
    return (
      <div className="flex flex-col gap-3">
        <div className="card p-5 flex flex-col gap-1">
          <h2 className="ts-section font-semibold mb-2">Decision recorded</h2>
          <div className="flex justify-between ts-body">
            <span className="text-muted">Transfer quantity</span>
            <span className="font-semibold">{proposal.transfer_qty.toLocaleString("en-IN")}</span>
          </div>
          <div className="flex justify-between ts-body">
            <span className="text-muted">Demand quantity</span>
            <span className="font-semibold">{proposal.demand_qty.toLocaleString("en-IN")}</span>
          </div>
          {proposal.status !== "reject" && proposal.decision_reason ? (
            <div className="mt-2">
              <div className="text-muted ts-small">Note</div>
              <div className="ts-body">{proposal.decision_reason}</div>
            </div>
          ) : null}
        </div>
        {withinUndo ? (
          <button
            className="btn-secondary self-start"
            onClick={() =>
              runOrFlashError(async () => {
                await undoProposal(proposal.id);
                await refresh();
              }, "Decision undone")
            }
          >
            Undo within 30 minutes
          </button>
        ) : null}
        <p className="ts-small text-muted">Recorded in the audit log with your name and time.</p>
        {toast ? <div className={`fixed bottom-5 right-5 z-50 rounded-lg text-white px-4 py-2.5 ts-body shadow-lg ${toastIsError ? "bg-fail" : "bg-ink"}`}>{toast}</div> : null}
        <CommentBox proposalId={proposal.id} onSent={refresh} />
      </div>
    );
  }

  return (
    <div className="card p-5 flex flex-col gap-3">
      <h2 className="ts-section font-semibold">Your decision</h2>
      <label className="ts-small text-muted">
        Transfer quantity
        <input
          type="number"
          className="mt-1 w-full h-8 px-2 rounded-md border border-line ts-body"
          value={transferQty}
          onChange={(e) => setTransferQty(Number(e.target.value))}
          onBlur={(e) => saveDraftOnBlur(Number(e.target.value), demandQty)}
        />
      </label>
      <label className="ts-small text-muted">
        Demand quantity
        <input
          type="number"
          className="mt-1 w-full h-8 px-2 rounded-md border border-line ts-body"
          value={demandQty}
          onChange={(e) => setDemandQty(Number(e.target.value))}
          onBlur={(e) => saveDraftOnBlur(transferQty, Number(e.target.value))}
        />
      </label>
      {draftSaved ? <p className="ts-small text-pass">Draft saved</p> : null}
      {draftError ? <p className="ts-small text-fail">{draftError}</p> : null}
      <label className="ts-small text-muted">
        Note
        <textarea
          className="mt-1 w-full border border-line rounded-md p-2 ts-body h-16"
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </label>

      <div className="flex flex-col gap-2">
        <button className="btn-primary" onClick={() => setShowApprove(true)}>
          Approve
        </button>
        <div className="flex items-center justify-between gap-2">
          <button
            className="btn-secondary"
            onClick={() =>
              runOrFlashError(async () => {
                await decideProposal(proposal.id, "change", { transferQty, demandQty, note, checked: true });
                await refresh();
              }, "Saved with your changes")
            }
          >
            Change and approve
          </button>
          <button className="text-fail ts-body" onClick={() => setShowReject(true)}>
            Reject
          </button>
        </div>
      </div>
      <p className="ts-small text-muted">
        Approval is recorded here. In phase 1 you raise the demand in iMMS yourself.
      </p>

      {toast ? <div className={`fixed bottom-5 right-5 z-50 rounded-lg text-white px-4 py-2.5 ts-body shadow-lg ${toastIsError ? "bg-fail" : "bg-ink"}`}>{toast}</div> : null}

      {showApprove ? (
        <ConfirmDialog
          title={`Approve proposal PR-${String(proposal.id).padStart(4, "0")}?`}
          figures={[
            { label: "Transfer", value: transferQty.toLocaleString("en-IN") },
            { label: "Demand", value: demandQty.toLocaleString("en-IN") },
            { label: "Cost now", value: formatMoneyIndian(proposal.options.find((o) => o.recommended)?.cost_now ?? proposal.options[0]?.cost_now ?? 0) },
          ]}
          confirmLabel="Approve"
          checkboxLabel={`I have checked stock at ${depotName(proposal.depot_code)}`}
          onClose={() => setShowApprove(false)}
          onConfirm={() =>
            runOrFlashError(async () => {
              await decideProposal(proposal.id, "approve", { transferQty, demandQty, note, checked: true });
              setShowApprove(false);
              await refresh();
            }, "Approved")
          }
        />
      ) : null}

      {showReject ? (
        <ReasonDialog
          title={`Reject proposal PR-${String(proposal.id).padStart(4, "0")}`}
          confirmLabel="Reject proposal"
          onClose={() => setShowReject(false)}
          onConfirm={(reason, rejectNote) =>
            runOrFlashError(async () => {
              await decideProposal(proposal.id, "reject", { rejectReason: reason, note: rejectNote, checked: true });
              setShowReject(false);
              await refresh();
            }, "Rejected")
          }
        />
      ) : null}

      <CommentBox proposalId={proposal.id} onSent={refresh} />
    </div>
  );
}

function CommentBox({ proposalId, onSent }: { proposalId: number; onSent: () => void }) {
  const [text, setText] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  return (
    <div className="flex flex-col gap-2 pt-3 border-t border-line">
      <label className="ts-small text-muted">
        Send a comment
        <textarea
          className="mt-1 w-full border border-line rounded-md p-2 ts-body h-14"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
      </label>
      {error ? <p className="ts-small text-fail">{error}</p> : null}
      <button
        className="btn-secondary self-start"
        disabled={!text.trim() || pending}
        onClick={async () => {
          setPending(true);
          setError(null);
          try {
            await commentOnProposal(proposalId, text);
            setText("");
            onSent();
          } catch {
            setError("Couldn't send - please try again");
          } finally {
            setPending(false);
          }
        }}
      >
        {pending ? "Sending..." : "Comment"}
      </button>
    </div>
  );
}

