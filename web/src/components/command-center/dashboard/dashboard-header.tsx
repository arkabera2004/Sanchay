import * as React from "react";
import { AppIcon } from "../ui/app-icon";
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
          <AppIcon name="home" size="xs" tone="quaternary" />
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
          icon="menu"
          label="Open navigation menu"
          size="md"
          shape="rounded"
          variant="subtle"
          onClick={onOpenSidebar}
          className="lg:hidden"
        />
        <IconButton
          icon="panel"
          label="Open incident details panel"
          size="md"
          shape="rounded"
          variant="subtle"
          onClick={onOpenIncidentPanel}
        />
      </div>
    </header>
  );
}
