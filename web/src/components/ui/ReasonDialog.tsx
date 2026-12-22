"use client";

import { useState } from "react";
import { Radio } from "@/components/ui/Radio";
import { DialogShell } from "@/components/ui/DialogShell";

const REASONS = ["Stock arrived since this was drafted", "Depot doesn't need it", "Wrong quantity", "Other"];

export function ReasonDialog({
  title,
  onConfirm,
  onClose,
}: {
  title: string;
  onConfirm: (reason: string, note: string) => Promise<void> | void;
  onClose: () => void;
}) {
  const [reason, setReason] = useState("");
  const [note, setNote] = useState("");
  const [pending, setPending] = useState(false);

  return (
    <DialogShell title={title} onClose={onClose}>
      <h2 className="ts-section font-semibold">{title}</h2>
      <div className="flex flex-col gap-1">
        {REASONS.map((r) => (
          <Radio key={r} name="reject-reason" checked={reason === r} onChange={() => setReason(r)} label={r} />
        ))}
      </div>
      <textarea
        className="border border-line rounded-md p-2 ts-body h-20"
        placeholder="Note (optional)"
        value={note}
        onChange={(e) => setNote(e.target.value)}
      />
      <div className="flex justify-end gap-2">
        <button className="btn-secondary" onClick={onClose}>
          Cancel
        </button>
        <button
          className="btn-primary disabled:opacity-40"
          disabled={!reason || pending}
          onClick={async () => {
            setPending(true);
            await onConfirm(reason, note);
            setPending(false);
          }}
        >
          {pending ? "Saving..." : "Reject"}
        </button>
      </div>
    </DialogShell>
  );
}
