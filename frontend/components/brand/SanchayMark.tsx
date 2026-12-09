/** Abstract mark: three stacked bars narrowing upward (a depot stock gauge). */
export function SanchayMark({ size = 32, className = "" }: { size?: number; className?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      className={`shrink-0 ${className}`}
      aria-hidden="true"
    >
      <rect x="4" y="20" width="24" height="6" rx="2" fill="var(--text-primary)" />
      <rect x="8" y="12" width="16" height="6" rx="2" fill="var(--text-primary)" opacity="0.7" />
      <rect x="12" y="4" width="8" height="6" rx="2" fill="var(--text-primary)" opacity="0.45" />
    </svg>
  );
}
