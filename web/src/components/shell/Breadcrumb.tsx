"use client";

import { usePathname } from "next/navigation";
import { sanchayProduct } from "@/config/products/sanchay";

const ALL_ITEMS = [...sanchayProduct.navTop, ...sanchayProduct.navGroups.flatMap((g) => g.items)];

/** Top bar page label (R-UI-00.05): matches the active nav item exactly; falls back to the first path segment for routes without one (e.g. item/proposal detail pages). */
export function Breadcrumb() {
  const pathname = usePathname();
  const match = ALL_ITEMS.find((item) => (item.href === "/" ? pathname === "/" : pathname.startsWith(item.href)));
  const fallback = pathname.split("/").filter(Boolean)[0];
  return <span className="ts-body font-medium">{match?.label ?? fallback ?? "Home"}</span>;
}
