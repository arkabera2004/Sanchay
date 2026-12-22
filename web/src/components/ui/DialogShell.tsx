"use client";

import { useRef } from "react";
import { useFocusTrap } from "@/lib/useFocusTrap";

/** Shared dialog chrome: traps focus, closes on Escape, and returns
 * focus to whatever triggered it on close (see useFocusTrap). */
export function DialogShell({
  title,
  onClose,
  children,
  width = "w-[420px]",
}: {
  title: string;
  onClose: () => void;
  children: React.ReactNode;
  width?: string;
}) {
  const panelRef = useRef<HTMLDivElement>(null);
  useFocusTrap(panelRef, onClose, true);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center" role="presentation">
      <button aria-label="Close" className="absolute inset-0 bg-ink/30" onClick={onClose} />
      <div
        ref={panelRef}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
        className={`relative bg-white rounded-xl border border-line p-5 ${width} flex flex-col gap-4 outline-none`}
      >
        {children}
      </div>
    </div>
  );
}
