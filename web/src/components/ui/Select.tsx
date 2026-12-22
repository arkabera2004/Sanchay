import { AppIcon } from "@/components/ui/icons";

/** A real <select> drives behavior (native keyboard nav, screen reader
 * support, touch) but is fully transparent - the visible chrome is 100%
 * custom, so nothing here reads as an OS-default control. */
export function Select({
  value,
  onChange,
  options,
  placeholder,
  ariaLabel,
}: {
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  placeholder: string;
  ariaLabel?: string;
}) {
  const selected = options.find((o) => o.value === value);
  return (
    <div className="relative inline-flex items-center h-9 pl-3 pr-8 rounded-md border border-line ts-body bg-white hover:bg-surface-2">
      <span className="truncate">{selected ? selected.label : placeholder}</span>
      <AppIcon name="chevron-down" className="absolute right-2 text-muted w-3 pointer-events-none" />
      <select
        aria-label={ariaLabel ?? placeholder}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        <option value="">{placeholder}</option>
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </div>
  );
}
