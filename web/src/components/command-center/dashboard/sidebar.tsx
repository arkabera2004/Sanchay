"use client";

import * as React from "react";
import {
  CalendarDays,
  Car,
  FileText,
  LayoutDashboard,
  Moon,
  Settings,
  TriangleAlert,
  Wrench,
  X,
  type IconComponent,
} from "../icons";

export interface SidebarItemProps {
  icon: IconComponent;
  label: string;
  active?: boolean;
  onClick?: () => void;
}

export function SidebarItem({
  icon: Icon,
  label,
  active = false,
  onClick,
}: SidebarItemProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      aria-current={active ? "page" : undefined}
      title={label}
      className={`flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-full transition-colors duration-150 ease-out active:scale-[0.96] disabled:pointer-events-none disabled:bg-cc-action-secondary-disabled disabled:text-cc-icon-quaternary cursor-pointer ${
        active
          ? "bg-cc-action-primary text-cc-icon-on-color hover:bg-cc-action-primary-hover focus-visible:bg-cc-action-primary-focused"
          : "bg-cc-action text-cc-icon-tertiary hover:bg-cc-raised-2 hover:text-cc-icon-secondary focus-visible:bg-cc-action-secondary-focused"
      }`}
    >
      <Icon
        className="h-[17px] w-[17px]"
        strokeWidth={active ? 1.9 : 1.6}
        aria-hidden="true"
      />
    </button>
  );
}

interface NavEntry {
  id: string;
  label: string;
  icon: IconComponent;
}

const PRIMARY_NAV: NavEntry[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "vehicles", label: "Vehicles", icon: Car },
  { id: "alerts", label: "Alerts", icon: TriangleAlert },
  { id: "calendar", label: "Calendar", icon: CalendarDays },
  { id: "maintenance", label: "Maintenance", icon: Wrench },
  { id: "documents", label: "Documents", icon: FileText },
];

const UTILITY_NAV: NavEntry[] = [
  { id: "theme", label: "Appearance", icon: Moon },
  { id: "settings", label: "Settings", icon: Settings },
];

/**
 * Compact 34px abstract geometric emblem for the automotive telemetry shell.
 * Contains no text so the rail remains purely symbolic.
 */
function BrandMark() {
  return (
    <div
      aria-label="Command Center"
      title="Command Center"
      className="flex h-[34px] w-[34px] shrink-0 items-center justify-center rounded-[10px] border border-cc-default bg-cc-raised"
    >
      <svg
        viewBox="0 0 24 24"
        className="h-[18px] w-[18px] text-cc-icon-primary"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M12 3L20 7.5V16.5L12 21L4 16.5V7.5L12 3Z"
          stroke="currentColor"
          strokeWidth="1.4"
          strokeLinejoin="round"
        />
        <path
          d="M12 7.5L16 12L12 16.5L8 12L12 7.5Z"
          fill="currentColor"
        />
      </svg>
    </div>
  );
}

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
      className="flex h-full w-[var(--cc-sidebar-width)] flex-col items-center border-r border-cc-muted bg-cc-container py-5"
    >
      {/* Top abstract brand mark */}
      <BrandMark />

      {/* Primary vertical icon navigation */}
      <nav
        aria-label="Main sections"
        className="mt-7 flex flex-col items-center gap-2.5"
      >
        {PRIMARY_NAV.map((item) => (
          <SidebarItem
            key={item.id}
            icon={item.icon}
            label={item.label}
            active={activeId === item.id}
            onClick={() => {
              onSelect?.(item.id);
              onCloseMobile?.();
            }}
          />
        ))}
      </nav>

      {/* Flexible spacer separating primary nav from bottom utility controls */}
      <div className="flex-1" aria-hidden="true" />

      {/* Bottom utility controls */}
      <div className="flex flex-col items-center gap-2.5 border-t border-cc-muted pt-4">
        {UTILITY_NAV.map((item) => (
          <SidebarItem
            key={item.id}
            icon={item.icon}
            label={item.label}
            active={activeId === item.id}
            onClick={() => {
              onSelect?.(item.id);
              onCloseMobile?.();
            }}
          />
        ))}
      </div>
    </aside>
  );

  return (
    <>
      {/* Desktop persistent narrow rail */}
      <div className="hidden h-full shrink-0 lg:flex">{navContent}</div>

      {/* Mobile overlay drawer */}
      {mobileOpen ? (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <button
            type="button"
            aria-label="Close navigation"
            onClick={onCloseMobile}
            className="absolute inset-0 bg-cc-scrim cursor-pointer"
          />
          <div className="relative z-10 flex h-full">
            {navContent}
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close sidebar"
              className="ml-2 mt-4 flex h-8 w-8 items-center justify-center rounded-full border border-cc-default bg-cc-raised text-cc-icon-secondary transition-colors duration-150 hover:text-cc-icon-primary cursor-pointer"
            >
              <X className="h-4 w-4" strokeWidth={1.6} />
            </button>
          </div>
        </div>
      ) : null}
    </>
  );
}
