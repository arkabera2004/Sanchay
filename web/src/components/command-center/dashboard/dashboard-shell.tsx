"use client";

import * as React from "react";
import {
  ACTION_FILTERS,
  ACTION_QUEUE_ROWS,
  FLEET_HEALTH,
  RECENT_ACTIVITY,
  type FilterKey,
} from "../data";
import { ActionQueue } from "./action-queue";
import { ActionTable } from "./action-table";
import { DashboardHeader } from "./dashboard-header";
import { HealthScoreCard } from "./health-score-card";
import { IncidentPanel } from "./incident-panel";
import { MapStage } from "./map-stage";
import { RecentActivity } from "./recent-activity";
import { Sidebar } from "./sidebar";

export function DashboardShell() {
  const [activeNav, setActiveNav] = React.useState("dashboard");
  const [selectedFilter, setSelectedFilter] = React.useState<FilterKey>("all");
  const [searchQuery, setSearchQuery] = React.useState("");
  const [activeIncidentId, setActiveIncidentId] = React.useState(
    ACTION_QUEUE_ROWS[0].id,
  );
  const [sidebarOpen, setSidebarOpen] = React.useState(false);
  const [panelOpen, setPanelOpen] = React.useState(false);

  const filteredRows = React.useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return ACTION_QUEUE_ROWS.filter((row) => {
      const matchesFilter =
        selectedFilter === "all" ||
        (selectedFilter === "critical" && row.priority === "critical") ||
        (selectedFilter === "warning" && row.priority === "warning") ||
        (selectedFilter === "info" && row.priority === "info") ||
        (selectedFilter === "open" && row.status === "open") ||
        (selectedFilter === "in_progress" && row.status === "in_progress") ||
        (selectedFilter === "today" && row.isToday);

      if (!matchesFilter) return false;
      if (!q) return true;

      return (
        row.asset.toLowerCase().includes(q) ||
        row.description.toLowerCase().includes(q) ||
        row.driver.toLowerCase().includes(q) ||
        row.location.toLowerCase().includes(q)
      );
    });
  }, [selectedFilter, searchQuery]);

  const activeIncident = React.useMemo(() => {
    return (
      ACTION_QUEUE_ROWS.find((row) => row.id === activeIncidentId) ??
      ACTION_QUEUE_ROWS[0]
    );
  }, [activeIncidentId]);

  const handleSelectRow = (id: string) => {
    setActiveIncidentId(id);
    if (typeof window !== "undefined" && window.innerWidth < 1280) {
      setPanelOpen(true);
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[var(--app-bg)] text-[var(--text-primary)]">
      {/* Left vertical icon navigation */}
      <Sidebar
        activeId={activeNav}
        onSelect={setActiveNav}
        mobileOpen={sidebarOpen}
        onCloseMobile={() => setSidebarOpen(false)}
      />

      {/* Center primary command workspace */}
      <main className="cc-scroll flex-1 min-w-0 overflow-y-auto bg-[var(--app-bg)] px-4 sm:px-6 lg:px-7">
        <div className="mx-auto max-w-[1280px]">
          <DashboardHeader
            onOpenSidebar={() => setSidebarOpen(true)}
            onOpenIncidentPanel={() => setPanelOpen(true)}
          />

          <MapStage
            activeAsset={activeIncident.asset}
            activeLocation={activeIncident.location}
          >
            <HealthScoreCard
              data={FLEET_HEALTH}
              onSeeAllAssets={() => setActiveNav("vehicles")}
            />
          </MapStage>

          <ActionQueue
            totalCount={54}
            filters={ACTION_FILTERS}
            selectedFilter={selectedFilter}
            onSelectFilter={setSelectedFilter}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
          >
            <ActionTable
              rows={filteredRows}
              activeId={activeIncident.id}
              onSelectRow={handleSelectRow}
            />
          </ActionQueue>

          <RecentActivity events={RECENT_ACTIVITY} />
        </div>
      </main>

      {/* Persistent desktop right-side incident panel */}
      <IncidentPanel
        incident={activeIncident}
        mobileOpen={panelOpen}
        onCloseMobile={() => setPanelOpen(false)}
      />
    </div>
  );
}
