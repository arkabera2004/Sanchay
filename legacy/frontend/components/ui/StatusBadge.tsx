export type Status = "critical" | "warning" | "success" | "info" | "pending" | "neutral";

// Tailwind's content scanner needs literal class names — a template-built
// `bg-status-${status}` would never get generated, so the full set is
// spelled out here and selected by key.
const statusClasses: Record<Status, string> = {
  critical: "bg-status-critical",
  warning: "bg-status-warning",
  success: "bg-status-success",
  info: "bg-status-info",
  pending: "bg-status-pending",
  neutral: "bg-status-neutral",
};

/** Status mapping: Healthy → success, Info → info, Warning → warning, Critical → error/critical. */
export function StatusBadge({ status, children }: { status: Status; children: React.ReactNode }) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-label-sm text-status-content ${statusClasses[status]}`}
    >
      {children}
    </span>
  );
}
