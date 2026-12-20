export type NavItem = { label: string; href: string; countKey?: string };

export const sanchayProduct = {
  key: "sanchay",
  name: "Sanchay",
  tagline: "Demand and inventory forecasting",
  apiBase: process.env.NEXT_PUBLIC_SANCHAY_API_BASE ?? "http://127.0.0.1:8010",
  workspace: "default",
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
