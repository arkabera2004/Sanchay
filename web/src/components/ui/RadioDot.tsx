/** A radio indicator for read-only/display selections (e.g. "which
 * source is active") - no OS-default radio chrome, just a styled dot. */
export function RadioDot({ checked }: { checked: boolean }) {
  return (
    <span
      className={`mt-1 w-4 h-4 shrink-0 rounded-full border flex items-center justify-center ${checked ? "border-action" : "border-line"}`}
      role="img"
      aria-label={checked ? "selected" : "not selected"}
    >
      {checked ? <span className="w-2 h-2 rounded-full bg-action" /> : null}
    </span>
  );
}
