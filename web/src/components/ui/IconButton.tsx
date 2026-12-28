import { AppIcon, type IconName } from "./icons";

/**
 * Icon-only control (R-SD-05.01/03/04): fixed 32px hit area, a required
 * accessible label (never relies on the icon alone), and a native title
 * attribute as the hover/focus tooltip.
 */
export function IconButton({
  icon,
  label,
  onClick,
  className = "",
  type = "button",
  disabledReason,
}: {
  icon: IconName;
  label: string;
  onClick?: () => void;
  className?: string;
  type?: "button" | "submit";
  /** Renders a disabled, honest control with this as its tooltip,
   * instead of a clickable button with no real effect - for a feature
   * this build genuinely has no backend for yet (CONTRACT-GAPS.md). */
  disabledReason?: string;
}) {
  if (disabledReason) {
    return (
      <button
        type="button"
        disabled
        aria-label={`${label} (${disabledReason})`}
        title={disabledReason}
        className={`w-8 h-8 inline-flex items-center justify-center rounded-md text-muted opacity-50 cursor-not-allowed ${className}`}
      >
        <AppIcon name={icon} />
      </button>
    );
  }
  return (
    <button
      type={type}
      onClick={onClick}
      aria-label={label}
      title={label}
      className={`w-8 h-8 inline-flex items-center justify-center rounded-md text-body hover:bg-surface-2 hover:text-ink ${className}`}
    >
      <AppIcon name={icon} />
    </button>
  );
}
