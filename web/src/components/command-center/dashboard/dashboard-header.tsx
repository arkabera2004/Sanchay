import * as React from "react";
import { Home, Menu, PanelRightOpen } from "../icons";
import { IconButton } from "../ui/icon-button";

export interface DashboardHeaderProps {
  onOpenSidebar?: () => void;
  onOpenIncidentPanel?: () => void;
}

export function DashboardHeader({
  onOpenSidebar,
  onOpenIncidentPanel,
}: DashboardHeaderProps) {
  return (
    <header className="flex items-end justify-between gap-4 pb-4 pt-5">
      <div className="min-w-0">
        <nav
          aria-label="Breadcrumb"
          className="flex items-center gap-1.5 text-[11.5px] leading-none text-muted"
        >
          <Home
            className="h-3 w-3 shrink-0 text-icon-muted"
            strokeWidth={1.6}
            aria-hidden="true"
          />
          <span aria-hidden="true" className="text-muted">
            /
          </span>
          <span className="text-tertiary">Dashboard</span>
        </nav>
        <h1 className="mt-1.5 text-[28px] font-normal leading-[32px] tracking-[-0.03em] text-primary sm:text-[32px] sm:leading-[36px]">
          Dashboard
        </h1>
      </div>

      {/* Responsive-only shell controls; hidden on desktop so the header stays uncluttered */}
      <div className="flex items-center gap-2 xl:hidden">
        <IconButton
          size="md"
          shape="rounded"
          variant="surface"
          onClick={onOpenSidebar}
          aria-label="Open navigation menu"
          className="lg:hidden"
        >
          <Menu className="h-4 w-4" strokeWidth={1.6} />
        </IconButton>
        <IconButton
          size="md"
          shape="rounded"
          variant="surface"
          onClick={onOpenIncidentPanel}
          aria-label="Open incident details panel"
        >
          <PanelRightOpen className="h-4 w-4" strokeWidth={1.6} />
        </IconButton>
      </div>
    </header>
  );
}
