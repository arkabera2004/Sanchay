"use client";

import * as React from "react";
import {
  Droplets,
  FileWarning,
  Gauge,
  MapPin,
  Thermometer,
  UserRound,
  X,
  Zap,
} from "lucide-react";
import type { ActionQueueRow } from "../data";
import { DriverCard } from "../ui/driver-card";
import { IconButton } from "../ui/icon-button";
import { MetricCard } from "../ui/metric-card";
import { StatusBadge } from "../ui/status-badge";

export interface IncidentPanelProps {
  incident: ActionQueueRow;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
}

const METRIC_ICONS = {
  temp: Thermometer,
  volt: Zap,
  coolant: Droplets,
  speed: Gauge,
} as const;

export function IncidentPanel({
  incident,
  mobileOpen = false,
  onCloseMobile,
}: IncidentPanelProps) {
  const [evacuationConfirmed, setEvacuationConfirmed] = React.useState(false);

  React.useEffect(() => {
    setEvacuationConfirmed(false);
  }, [incident.id]);

  const panelBody = (
    <aside
      aria-label="Incident details"
      className="flex h-full w-full flex-col border-l border-[var(--border)] bg-[var(--surface-0)] xl:w-[var(--cc-panel-width)]"
    >
      {/* Top header */}
      <div className="flex items-start justify-between gap-3 border-b border-[var(--border-subtle)] px-4 pb-3.5 pt-5">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="tabular-nums text-[15px] font-medium leading-[20px] tracking-[-0.015em] text-[var(--text-primary)]">
              {incident.asset}: Incident
            </h2>
            <StatusBadge status={incident.priority} compact />
          </div>
          <p className="mt-2 flex items-center gap-1.5 text-[11.5px] leading-[16px] text-[var(--text-tertiary)]">
            <MapPin
              className="h-3.5 w-3.5 shrink-0 text-[var(--text-muted)]"
              strokeWidth={1.6}
              aria-hidden="true"
            />
            <span className="truncate">Incident detected: {incident.location}</span>
          </p>
        </div>

        <IconButton
          size="sm"
          variant="ghost"
          shape="rounded"
          aria-label="Close incident panel"
          onClick={onCloseMobile}
          className="xl:hidden"
        >
          <X className="h-4 w-4" strokeWidth={1.6} />
        </IconButton>
      </div>

      {/* Scrollable interior sections */}
      <div className="cc-scroll flex-1 overflow-y-auto px-4 py-4">
        {/* Vehicle preview area */}
        <div className="cc-surface-card relative overflow-hidden rounded-[14px] px-3 py-4">
          <div className="flex items-center justify-between text-[10px] font-medium uppercase tracking-[0.09em] text-[var(--text-muted)]">
            <span>Telemetry Preview</span>
            <span className="tabular-nums text-[var(--text-tertiary)]">
              {incident.asset}
            </span>
          </div>

          {/* Minimalist monochrome automotive silhouette wireframe */}
          <div className="relative mt-2 flex items-center justify-center py-2">
            <svg
              aria-hidden="true"
              viewBox="0 0 300 104"
              className="h-[88px] w-full max-w-[260px]"
              fill="none"
            >
              {/* Soft studio floor shadow */}
              <ellipse
                cx="150"
                cy="88"
                rx="124"
                ry="7"
                fill="rgba(255,255,255,0.035)"
              />
              {/* Sleek side profile facing right: rear trunk left -> long hood right */}
              <path
                d="M28 71 L28 56 C28 50 32 45 40 43 L62 40 L94 23 C106 17 124 15 148 15 C172 15 190 21 208 38 L254 44 C269 46 277 52 278 61 L278 69 C278 73 275 76 270 76 L248 76 M204 76 L98 76 M52 76 L34 76 C30 76 28 74 28 71 Z"
                fill="rgba(255,255,255,0.025)"
                stroke="rgba(255,255,255,0.56)"
                strokeWidth="1.35"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {/* Greenhouse / cabin glazing */}
              <path
                d="M78 39 L100 26 C112 20 128 19 148 19 C168 19 183 24 198 39 L78 39 Z"
                fill="rgba(255,255,255,0.055)"
                stroke="rgba(255,255,255,0.22)"
                strokeWidth="1"
                strokeLinejoin="round"
              />
              {/* B-pillar & shoulder crease */}
              <line
                x1="140"
                y1="19"
                x2="138"
                y2="39"
                stroke="rgba(255,255,255,0.22)"
                strokeWidth="1"
              />
              <path
                d="M46 53 L264 53"
                stroke="rgba(255,255,255,0.12)"
                strokeWidth="1"
                strokeLinecap="round"
              />
              {/* Front bay thermal highlight for critical/warning states */}
              {incident.priority !== "info" ? (
                <g>
                  <circle
                    cx="236"
                    cy="55"
                    r="16"
                    fill={
                      incident.priority === "critical"
                        ? "rgba(229,72,77,0.14)"
                        : "rgba(224,138,47,0.13)"
                    }
                  />
                  <circle
                    cx="236"
                    cy="55"
                    r="9"
                    fill={
                      incident.priority === "critical"
                        ? "rgba(229,72,77,0.2)"
                        : "rgba(224,138,47,0.18)"
                    }
                    stroke={
                      incident.priority === "critical"
                        ? "rgba(229,72,77,0.6)"
                        : "rgba(224,138,47,0.55)"
                    }
                    strokeWidth="1"
                  />
                  <circle
                    cx="236"
                    cy="55"
                    r="2.4"
                    fill={
                      incident.priority === "critical" ? "#e5484d" : "#e08a2f"
                    }
                  />
                </g>
              ) : null}
              {/* Rear taillight bar & front LED headlight */}
              <path
                d="M28 50 L36 50"
                stroke="rgba(229,72,77,0.72)"
                strokeWidth="1.75"
                strokeLinecap="round"
              />
              <path
                d="M265 52 L277 54"
                stroke="rgba(255,255,255,0.82)"
                strokeWidth="1.75"
                strokeLinecap="round"
              />
              {/* Front & rear wheels */}
              <g>
                <circle cx="75" cy="76" r="16" fill="#0d0f11" stroke="rgba(255,255,255,0.52)" strokeWidth="1.4" />
                <circle cx="75" cy="76" r="8" stroke="rgba(255,255,255,0.2)" strokeWidth="1" />
                <circle cx="75" cy="76" r="2.2" fill="rgba(255,255,255,0.34)" />
                <circle cx="226" cy="76" r="16" fill="#0d0f11" stroke="rgba(255,255,255,0.52)" strokeWidth="1.4" />
                <circle cx="226" cy="76" r="8" stroke="rgba(255,255,255,0.2)" strokeWidth="1" />
                <circle cx="226" cy="76" r="2.2" fill="rgba(255,255,255,0.34)" />
              </g>
            </svg>
          </div>

          <div className="mt-1 flex items-center justify-between border-t border-[var(--border-subtle)] pt-2.5 text-[10.5px] text-[var(--text-muted)]">
            <span>Unit class: EV-Utility</span>
            <span className="tabular-nums text-[var(--text-tertiary)]">
              Updated {incident.time}
            </span>
          </div>
        </div>

        {/* Driver section */}
        <div className="mt-4">
          <div className="mb-2 text-[10.5px] font-medium uppercase tracking-[0.08em] text-[var(--text-muted)]">
            Driver
          </div>
          <DriverCard
            name={incident.driver}
            statusText={incident.conciergeStatus}
            active
          />
        </div>

        {/* Telemetry Data section */}
        <div className="mt-5">
          <div className="flex items-center justify-between">
            <h3 className="text-[10.5px] font-medium uppercase tracking-[0.08em] text-[var(--text-muted)]">
              Telemetry Data
            </h3>
            <span className="tabular-nums text-[10.5px] text-[var(--text-muted)]">
              Live
            </span>
          </div>

          {/* Primary Issue box */}
          <div
            className={`mt-2 rounded-[10px] border px-3 py-2.5 ${
              incident.priority === "critical"
                ? "border-[var(--status-critical-border)] bg-[var(--status-critical-soft)]"
                : incident.priority === "warning"
                  ? "border-[var(--status-warning-border)] bg-[var(--status-warning-soft)]"
                  : "border-[var(--border)] bg-[var(--surface-1)]"
            }`}
          >
            <div className="text-[10px] font-medium uppercase tracking-[0.07em] text-[var(--text-secondary)]">
              Primary Issue:
            </div>
            <p className="mt-0.5 text-[12px] font-medium leading-[17px] text-[var(--text-primary)]">
              {incident.summary}
            </p>
          </div>

          {/* 2x2 metric grid */}
          <div className="mt-2.5 grid grid-cols-2 gap-2">
            {incident.metrics.map((metric) => {
              const Icon =
                METRIC_ICONS[metric.id as keyof typeof METRIC_ICONS] ?? Gauge;
              return (
                <MetricCard
                  key={metric.id}
                  label={metric.label}
                  value={metric.value}
                  unit={metric.unit}
                  delta={metric.delta}
                  tone={metric.tone}
                  icon={Icon}
                />
              );
            })}
          </div>
        </div>
      </div>

      {/* Bottom pinned actions */}
      <div className="border-t border-[var(--border-subtle)] bg-[var(--surface-0)] p-4">
        <button
          type="button"
          onClick={() => setEvacuationConfirmed(true)}
          className={`inline-flex h-[40px] w-full items-center justify-center rounded-[10px] text-[12.5px] font-medium tracking-[0.005em] transition-all duration-200 active:scale-[0.985] cursor-pointer ${
            evacuationConfirmed
              ? "border border-[var(--status-success-border)] bg-[var(--status-success-soft)] text-[#6bd1a2]"
              : "bg-[var(--cta-bg)] text-[var(--cta-text)] hover:bg-[var(--cta-bg-hover)] shadow-[0_2px_14px_-4px_rgba(255,255,255,0.22)]"
          }`}
        >
          {evacuationConfirmed ? "Evacuation Dispatched" : "Confirm Evacuation"}
        </button>

        <div className="mt-2 grid grid-cols-2 gap-2">
          <button
            type="button"
            className="inline-flex h-[34px] items-center justify-center gap-1.5 rounded-[9px] border border-[var(--border)] bg-[var(--surface-1)] px-2.5 text-[11.5px] font-medium text-[var(--text-secondary)] transition-all duration-150 hover:border-[var(--border-strong)] hover:bg-[var(--surface-2)] hover:text-[var(--text-primary)] cursor-pointer"
          >
            <UserRound className="h-3.5 w-3.5 text-[var(--text-muted)]" strokeWidth={1.6} />
            <span>View Profile</span>
          </button>
          <button
            type="button"
            className="inline-flex h-[34px] items-center justify-center gap-1.5 rounded-[9px] border border-[var(--border)] bg-[var(--surface-1)] px-2.5 text-[11.5px] font-medium text-[var(--text-secondary)] transition-all duration-150 hover:border-[var(--border-strong)] hover:bg-[var(--surface-2)] hover:text-[var(--text-primary)] cursor-pointer"
          >
            <FileWarning className="h-3.5 w-3.5 text-[var(--text-muted)]" strokeWidth={1.6} />
            <span>Insurance Claim</span>
          </button>
        </div>
      </div>
    </aside>
  );

  return (
    <>
      {/* Persistent right panel on large desktop widths */}
      <div className="hidden xl:flex h-full shrink-0">{panelBody}</div>

      {/* Overlay drawer on medium/mobile widths */}
      {mobileOpen ? (
        <div className="fixed inset-0 z-50 flex justify-end xl:hidden">
          <button
            type="button"
            aria-label="Close incident details overlay"
            onClick={onCloseMobile}
            className="absolute inset-0 bg-black/70 backdrop-blur-[2px] cursor-pointer"
          />
          <div className="relative z-10 h-full w-full max-w-[360px] shadow-[var(--shadow-panel)]">
            {panelBody}
          </div>
        </div>
      ) : null}
    </>
  );
}
