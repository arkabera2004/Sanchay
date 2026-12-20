"use client";

import { useState } from "react";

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
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <button aria-label="Close" className="absolute inset-0 bg-ink/30" onClick={onClose} />
      <div className="relative bg-white rounded-xl border border-line p-5 w-[420px] flex flex-col gap-4">
        <h2 className="text-[15px] font-semibold">{title}</h2>
        <div className="flex flex-col gap-1">
          {REASONS.map((r) => (
            <label key={r} className="flex items-center gap-2 text-[13px]">
              <input type="radio" name="reject-reason" checked={reason === r} onChange={() => setReason(r)} />
              {r}
            </label>
          ))}
        </div>
        <textarea
          className="border border-line rounded-md p-2 text-[13px] h-20"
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
      </div>
    </div>
  );
}
