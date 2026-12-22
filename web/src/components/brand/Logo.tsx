import { AppIcon } from "@/components/ui/icons";
import { sanchayProduct } from "@/config/products/sanchay";

/**
 * Sidebar wordmark (R-UI-00.01): orange tile with a warehouse glyph,
 * "Sanchay" bold, "Stores" as a muted tag beside it. Paper's original
 * asset wasn't reachable this session (paper-desktop MCP didn't
 * connect), so the tile is a drawn SVG-equivalent (FA glyph on a
 * rounded square), not a crop - see DECISIONS.md.
 */
export function Logo() {
  return (
    <div className="flex items-center gap-2">
      <span className="w-8 h-8 shrink-0 rounded-lg bg-action flex items-center justify-center text-white">
        <AppIcon name="depots" className="text-sm" />
      </span>
      <span className="flex items-baseline gap-1.5">
        <span className="font-semibold ts-section tracking-[-0.01em]">{sanchayProduct.name}</span>
        <span className="ts-table-header text-muted">Stores</span>
      </span>
    </div>
  );
}
