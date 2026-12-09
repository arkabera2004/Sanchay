"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { AppIcon } from "@/components/ui/AppIcon";
import { Tooltip } from "@/components/ui/Tooltip";
import type { NavItem } from "@/lib/nav";

export function SidebarItem({ href, label, icon }: NavItem) {
  const pathname = usePathname();
  const isActive = href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <Tooltip label={label} side="right">
      <Link
        href={href}
        aria-label={label}
        aria-current={isActive ? "page" : undefined}
        className={`flex h-9 w-9 items-center justify-center rounded-full transition-colors duration-150 ${
          isActive
            ? "bg-[var(--action-primary-default)] text-icon-on-color"
            : "bg-action text-icon-tertiary hover:bg-raised hover:text-icon-secondary"
        }`}
      >
        <AppIcon name={icon} size="lg" />
      </Link>
    </Tooltip>
  );
}
