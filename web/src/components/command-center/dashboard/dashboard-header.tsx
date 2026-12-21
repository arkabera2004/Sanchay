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
          className="cc-type-caption flex items-center gap-1.5 text-cc-tertiary"
        >
          <Home
            className="h-3 w-3 shrink-0 text-cc-icon-quaternary"
            strokeWidth={1.6}
            aria-hidden="true"
          />
          <span aria-hidden="true" className="text-cc-quaternary">
            /
          </span>
          <span className="text-cc-tertiary">Dashboard</span>
        </nav>
        <h1 className="cc-type-display-page mt-1.5 text-cc-primary">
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
