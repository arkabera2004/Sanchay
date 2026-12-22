/** Real checkbox input for behavior/accessibility (keyboard, screen
 * reader), visually replaced with a custom box - no OS-default chrome. */
export function Checkbox({
  checked,
  onChange,
  label,
}: {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: string;
}) {
  return (
    <label className="flex items-center gap-2 ts-body cursor-pointer">
      <span className="relative w-4 h-4 shrink-0">
        <input
          type="checkbox"
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          className="peer absolute inset-0 opacity-0 cursor-pointer"
        />
        <span className="absolute inset-0 rounded border border-line peer-checked:bg-action peer-checked:border-action peer-focus-visible:ring-2 peer-focus-visible:ring-action/40 flex items-center justify-center pointer-events-none">
          {checked ? (
            <svg viewBox="0 0 16 16" className="w-3 h-3 text-white" fill="none" stroke="currentColor" strokeWidth={2}>
              <path d="M3 8l3 3 7-7" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          ) : null}
        </span>
      </span>
      {label}
    </label>
  );
}
