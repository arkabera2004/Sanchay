"use client";

import * as React from "react";
import {
  Activity,
  Bell,
  CarFront,
  Compass,
  HelpCircle,
  LayoutGrid,
  Map,
  Settings,
  ShieldAlert,
  SlidersHorizontal,
  Users,
  X,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

export interface SidebarItemProps {
  icon: LucideIcon;
  label: string;
  active?: boolean;
  badgeDot?: boolean;
  onClick?: () => void;
}

export function SidebarItem({
  icon: Icon,
  label,
  active = false,
  badgeDot = false,
  onClick,
}: SidebarItemProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      aria-current={active ? "page" : undefined}
      title={label}
      className={`group relative flex h-10 w-10 items-center justify-center rounded-full transition-all duration-200 ease-out active:scale-[0.95] cursor-pointer ${
        active
          ? "bg-[var(--cta-bg)] text-[var(--cta-text)] shadow-[0_2px_14px_-2px_rgba(255,255,255,0.28)]"
          : "bg-[var(--surface-2)] text-[var(--text-tertiary)] border border-transparent hover:border-[var(--border)] hover:bg-[var(--surface-3)] hover:text-[var(--text-primary)]"
      }`}
    >
      <Icon
        className="h-[17px] w-[17px] transition-transform duration-200 group-hover:scale-[1.04]"
        strokeWidth={active ? 1.9 : 1.55}
        aria-hidden="true"
      />
      {badgeDot && !active ? (
        <span
          aria-hidden="true"
          className="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-[var(--status-critical)] ring-2 ring-[var(--surface-2)]"
        />
      ) : null}
    </button>
  );
}

interface NavEntry {
  id: string;
  label: string;
  icon: LucideIcon;
  badgeDot?: boolean;
}

const PRIMARY_NAV: NavEntry[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutGrid },
  { id: "map", label: "Live Map", icon: Map },
  { id: "fleet", label: "Fleet Assets", icon: CarFront },
  { id: "incidents", label: "Incidents", icon: ShieldAlert, badgeDot: true },
  { id: "telemetry", label: "Telemetry", icon: Activity },
  { id: "drivers", label: "Drivers", icon: Users },
];

const UTILITY_NAV: NavEntry[] = [
  { id: "alerts", label: "Notifications", icon: Bell, badgeDot: true },
  { id: "controls", label: "Preferences", icon: SlidersHorizontal },
  { id: "help", label: "Support", icon: HelpCircle },
  { id: "settings", label: "Settings", icon: Settings },
];

export interface SidebarProps {
  activeId?: string;
  onSelect?: (id: string) => void;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
}

export function Sidebar({
  activeId = "dashboard",
  onSelect,
  mobileOpen = false,
  onCloseMobile,
}: SidebarProps) {
  const navContent = (
    <aside
      aria-label="Primary navigation"
      className="flex h-full w-[var(--cc-sidebar-width)] flex-col items-center justify-between border-r border-[var(--border)] bg-[var(--background)] py-4"
    >
      {/* Top brand mark + close button on mobile */}
      <div className="flex flex-col items-center gap-5">
        <div className="relative flex h-10 w-10 items-center justify-center rounded-[12px] border border-[var(--border-strong)] bg-[var(--surface-1)] text-[var(--text-primary)] shadow-[var(--shadow-subtle)]">
          <Compass className="h-[18px] w-[18px]" strokeWidth={1.6} aria-hidden="true" />
        </div>

        <nav className="flex flex-col items-center gap-2.5">
          {PRIMARY_NAV.map((item) => (
            <SidebarItem
              key={item.id}
              icon={item.icon}
              label={item.label}
              badgeDot={item.badgeDot}
              active={activeId === item.id}
              onClick={() => {
                onSelect?.(item.id);
                onCloseMobile?.();
              }}
            />
          ))}
        </nav>
      </div>

      {/* Bottom utility controls */}
      <div className="flex flex-col items-center gap-2 border-t border-[var(--border-subtle)] pt-4">
        {UTILITY_NAV.map((item) => (
          <SidebarItem
            key={item.id}
            icon={item.icon}
            label={item.label}
            badgeDot={item.badgeDot}
            active={activeId === item.id}
            onClick={() => {
              onSelect?.(item.id);
              onCloseMobile?.();
            }}
          />
        ))}
        <div
          aria-label="Operator profile"
          title="Command Operator"
          className="mt-1.5 flex h-9 w-9 items-center justify-center rounded-full border border-[var(--border-strong)] bg-[var(--surface-3)] text-[10.5px] font-medium tracking-[0.06em] text-[var(--text-secondary)]"
        >
          OP
        </div>
      </div>
    </aside>
  );

  return (
    <>
      {/* Desktop persistent narrow rail */}
      <div className="hidden lg:flex h-full shrink-0">{navContent}</div>

      {/* Mobile slide-over navigation */}
      {mobileOpen ? (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <button
            type="button"
            aria-label="Close navigation"
            onClick={onCloseMobile}
            className="absolute inset-0 bg-black/70 backdrop-blur-[2px] cursor-pointer"
          />
          <div className="relative z-10 flex h-full">
            {navContent}
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close sidebar"
              className="ml-2 mt-4 flex h-8 w-8 items-center justify-center rounded-full border border-[var(--border-strong)] bg-[var(--surface-2)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] cursor-pointer"
            >
              <X className="h-4 w-4" strokeWidth={1.6} />
            </button>
          </div>
        </div>
      ) : null}
    </>
  );
}
