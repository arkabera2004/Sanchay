"use client";

import { useState } from "react";

export function ConfirmDialog({
  title,
  figures,
  confirmLabel,
  onConfirm,
  onClose,
}: {
  title: string;
  figures: { label: string; value: string }[];
  confirmLabel: string;
  onConfirm: () => Promise<void> | void;
  onClose: () => void;
}) {
  const [checked, setChecked] = useState(false);
  const [pending, setPending] = useState(false);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <button aria-label="Close" className="absolute inset-0 bg-ink/30" onClick={onClose} />
      <div className="relative bg-white rounded-xl border border-line p-5 w-[420px] flex flex-col gap-4">
        <h2 className="text-[15px] font-semibold">{title}</h2>
        <dl className="flex flex-col gap-1 text-[13px]">
          {figures.map((f) => (
            <div key={f.label} className="flex justify-between">
              <dt className="text-muted">{f.label}</dt>
              <dd className="font-semibold">{f.value}</dd>
            </div>
          ))}
        </dl>
        <label className="flex items-center gap-2 text-[13px]">
          <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
          I have checked these figures
        </label>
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
      </div>
    </div>
  );
}
