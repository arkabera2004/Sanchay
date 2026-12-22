/** Real radio input for behavior/accessibility (keyboard, screen
 * reader, grouping), visually replaced with a custom dot. */
export function Radio({
  name,
  checked,
  onChange,
  label,
}: {
  name: string;
  checked: boolean;
  onChange: () => void;
  label: string;
}) {
  return (
    <label className="flex items-center gap-2 ts-body cursor-pointer">
      <span className="relative w-4 h-4 shrink-0">
        <input
          type="radio"
          name={name}
          checked={checked}
          onChange={onChange}
          className="peer absolute inset-0 opacity-0 cursor-pointer"
        />
        <span className="absolute inset-0 rounded-full border border-line peer-checked:border-action peer-focus-visible:ring-2 peer-focus-visible:ring-action/40 flex items-center justify-center pointer-events-none">
          {checked ? <span className="w-2 h-2 rounded-full bg-action" /> : null}
        </span>
      </span>
      {label}
    </label>
  );
}
