"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { AppIcon } from "@/components/ui/AppIcon";
import { NAV_ITEMS } from "@/lib/nav";

const MOBILE_ITEMS = NAV_ITEMS.slice(0, 4);

export function MobileTabBar() {
  const pathname = usePathname();
  return (
    <nav aria-label="Mobile" className="md:hidden fixed inset-x-0 bottom-0 z-40 grid grid-cols-4 border-t border-muted bg-container">
      {MOBILE_ITEMS.map((item) => {
        const isActive = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        return (
          <Link
            key={item.href}
            href={item.href}
            className={`flex flex-col items-center gap-1 py-2.5 text-caption ${isActive ? "text-primary" : "text-tertiary"}`}
          >
            <AppIcon name={item.icon} size="lg" />
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
