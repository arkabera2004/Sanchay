import { sanchayProduct } from "@/config/products/sanchay";

/**
 * Sidebar wordmark (R-UI-00.01): gradient orange tile with a stacked-bars
 * mark (three rounded bars, widening downward - a stock-pile glyph
 * matching Sanchay's own logo art), "Sanchay" bold, "Stores" as a muted
 * tag beside it.
 */
export function Logo() {
  return (
    <div className="flex items-center gap-2">
      <span className="w-8 h-8 shrink-0 rounded-[7px] bg-[linear-gradient(180deg,var(--grad-action-start),var(--grad-action-end))] flex items-center justify-center">
        <svg width="20" height="20" viewBox="0 0 32 32" aria-hidden="true">
          <rect x="11" y="9" width="10" height="3" rx="1.5" fill="white" />
          <rect x="9" y="14" width="14" height="3" rx="1.5" fill="white" />
          <rect x="7" y="19" width="18" height="3" rx="1.5" fill="white" />
        </svg>
      </span>
      <span className="flex items-baseline gap-1.5">
        <span className="font-semibold ts-section tracking-[-0.01em]">{sanchayProduct.name}</span>
        <span className="ts-small text-muted">Stores</span>
      </span>
    </div>
  );
}
