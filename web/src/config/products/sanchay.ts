import type { IconName } from "@/components/ui/icons";

export type NavItem = {
  label: string;
  href: string;
  countKey?: string;
  icon: IconName;
  countTone?: "amber";
  // Static schedule label (e.g. "Mon" for the weekly run day) - not a
  // metric, so it's fixed chrome text rather than something the API owns.
  badge?: string;
};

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
    { label: "Home", href: "/", icon: "home" },
    { label: "Exceptions", href: "/exceptions", countKey: "items_at_risk", icon: "exceptions", countTone: "amber" },
    { label: "Weekly run", href: "/run", icon: "weekly-run", badge: "Mon" },
  ] as NavItem[],
  navGroups: [
    {
      label: "Planning",
      items: [
        { label: "Items", href: "/items", countKey: "items_checked", icon: "items" },
        { label: "Depots", href: "/depots", countKey: "depots_checked", icon: "depots" },
        { label: "Proposals", href: "/proposals", countKey: "proposals_waiting", icon: "proposals" },
      ] as NavItem[],
    },
    {
      label: "Models",
      items: [
        { label: "Forecast accuracy", href: "/accuracy", icon: "forecast-accuracy" },
        { label: "Stock policy", href: "/policy", icon: "stock-policy" },
      ] as NavItem[],
    },
    {
      label: "Analytics",
      items: [
        { label: "Inventory health", href: "/analytics/inventory", icon: "analytics-inventory" },
        { label: "ABC-VED analysis", href: "/analytics/abc-ved", icon: "analytics-abc-ved" },
        { label: "Consumption trends", href: "/analytics/consumption", icon: "analytics-consumption" },
        { label: "Vendor performance", href: "/analytics/vendors", icon: "analytics-vendors" },
        { label: "Orders and dues", href: "/analytics/orders", icon: "analytics-orders" },
        { label: "Decisions and impact", href: "/analytics/impact", icon: "analytics-impact" },
      ] as NavItem[],
    },
    {
      label: "Workspace",
      items: [
        { label: "Data sources", href: "/sources", icon: "data-sources" },
        { label: "Audit log", href: "/audit", icon: "audit-log" },
      ] as NavItem[],
    },
  ],
} as const;
