// Plain data only (no next/headers) so this is safe to import from
// both server modules (lib/identity.ts) and the client-side Sidebar
// switcher, unlike lib/identity.ts itself.

export type ViewerRole = "stores_officer" | "controlling_officer";

export const VIEWER_COOKIE = "sanchay_viewer_role";

export const VIEWERS: Record<
  ViewerRole,
  { role: ViewerRole; depot: string | null; actor: string; label: string; sublabel: string; initial: string }
> = {
  stores_officer: {
    role: "stores_officer",
    depot: "WD-A",
    actor: "stores.officer@sanchay.local",
    label: "Stores officer",
    sublabel: "Wagon depot A",
    initial: "S",
  },
  controlling_officer: {
    role: "controlling_officer",
    depot: null,
    actor: "controlling.officer@sanchay.local",
    label: "Controlling officer",
    sublabel: "All depots",
    initial: "C",
  },
};

export function isViewerRole(value: string): value is ViewerRole {
  return value === "stores_officer" || value === "controlling_officer";
}
