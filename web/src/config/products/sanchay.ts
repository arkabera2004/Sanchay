export type NavItem = { label: string; href: string; countKey?: string };

export const sanchayProduct = {
  key: "sanchay",
  name: "Sanchay",
  tagline: "Demand and inventory forecasting",
  apiBase: process.env.NEXT_PUBLIC_SANCHAY_API_BASE ?? "http://127.0.0.1:8010",
  workspace: "default",
  // Phase 1 has no real auth (Board 3 S6.17) - the API trusts
  // X-Role/X-Depot headers as given. This is the one place that
  // simulated identity is set, server-side only (never sent from the
  // browser directly - see lib/actions.ts), so swapping in a real
  // session later only touches this file.
  identity: { role: "stores_officer" as const, depot: "WD-A", actor: "stores.officer@sanchay.local" },
  navTop: [
    { label: "Home", href: "/" },
    { label: "Exceptions", href: "/exceptions", countKey: "items_at_risk" },
    { label: "Weekly run", href: "/run" },
  ] as NavItem[],
  navGroups: [
    {
      label: "Planning",
      items: [
        { label: "Items", href: "/items", countKey: "items_checked" },
        { label: "Depots", href: "/depots", countKey: "depots_checked" },
        { label: "Proposals", href: "/proposals", countKey: "proposals_waiting" },
      ] as NavItem[],
    },
    {
      label: "Models",
      items: [
        { label: "Forecast accuracy", href: "/accuracy" },
        { label: "Stock policy", href: "/policy" },
      ] as NavItem[],
    },
    {
      label: "Workspace",
      items: [
        { label: "Data sources", href: "/sources" },
        { label: "Audit log", href: "/audit" },
      ] as NavItem[],
    },
  ],
} as const;
