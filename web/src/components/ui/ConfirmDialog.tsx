"use client";

import { useState } from "react";
import { Checkbox } from "@/components/ui/Checkbox";
import { DialogShell } from "@/components/ui/DialogShell";

export function ConfirmDialog({
  title,
  figures,
  confirmLabel,
  checkboxLabel = "I have checked these figures",
  onConfirm,
  onClose,
}: {
  title: string;
  figures: { label: string; value: string }[];
  confirmLabel: string;
  checkboxLabel?: string;
  onConfirm: () => Promise<void> | void;
  onClose: () => void;
}) {
  const [checked, setChecked] = useState(false);
  const [pending, setPending] = useState(false);

  return (
    <DialogShell title={title} onClose={onClose}>
      <h2 className="ts-section font-semibold">{title}</h2>
      <dl className="flex flex-col gap-1 ts-body">
        {figures.map((f) => (
          <div key={f.label} className="flex justify-between">
            <dt className="text-muted">{f.label}</dt>
            <dd className="font-semibold">{f.value}</dd>
          </div>
        ))}
      </dl>
      <Checkbox checked={checked} onChange={setChecked} label={checkboxLabel} />
      <div className="flex justify-end gap-2">
        <button className="btn-secondary" onClick={onClose}>
          Cancel
        </button>
        <button
          className="btn-primary disabled:opacity-40"
          disabled={!checked || pending}
          onClick={async () => {
            setPending(true);
            await onConfirm();
            setPending(false);
          }}
        >
          {pending ? "Saving..." : confirmLabel}
        </button>
      </div>
    </DialogShell>
  );
}
