export interface FilterChipProps {
  label: string;
  active?: boolean;
  count?: number;
  onClick?: () => void;
}

export function FilterChip({ label, active = false, count, onClick }: FilterChipProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={`inline-flex items-center gap-1.5 rounded-full px-3 h-7 text-label-sm transition-colors duration-150 ${
        active
          ? "bg-[var(--action-primary-default)] text-on-color"
          : "bg-action text-secondary hover:bg-raised"
      }`}
    >
      {label}
      {typeof count === "number" && (
        <span className={active ? "text-on-color" : "text-tertiary"}>{count}</span>
      )}
    </button>
  );
}
