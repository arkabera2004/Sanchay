import type { IconName } from "./icons";

export interface NavItem {
  href: string;
  label: string;
  icon: IconName;
}

export const NAV_ITEMS: NavItem[] = [
  { href: "/", label: "Dashboard", icon: "dashboard" },
  { href: "/items", label: "Items", icon: "item" },
  { href: "/exceptions", label: "Exceptions", icon: "exceptions" },
  { href: "/forecasts", label: "Forecasts", icon: "forecast" },
  { href: "/policy", label: "Policy", icon: "policy" },
  { href: "/proposals", label: "Proposals", icon: "proposals" },
  { href: "/runs", label: "Agent runs", icon: "runs" },
  { href: "/benchmark", label: "Benchmark", icon: "benchmark" },
  { href: "/bodham", label: "Ask Bodham", icon: "bodham" },
  { href: "/rulebook", label: "Rule book", icon: "rulebook" },
];

export const UTILITY_NAV_ITEMS: NavItem[] = [
  { href: "/settings", label: "Settings", icon: "settings" },
];
