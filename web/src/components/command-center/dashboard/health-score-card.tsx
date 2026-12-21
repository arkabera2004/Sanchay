"use client";

import * as React from "react";
import { ArrowUpRight, ChevronDown, Info } from "lucide-react";
import type { FleetHealthData } from "../data";

export interface HealthScoreCardProps {
  data: FleetHealthData;
  onSeeAllAssets?: () => void;
}

const PERIOD_OPTIONS = ["Today", "Last 7 days", "Last 30 days"];

export function HealthScoreCard({
  data,
  onSeeAllAssets,
}: HealthScoreCardProps) {
  const [period, setPeriod] = React.useState(data.period);
  const [menuOpen, setMenuOpen] = React.useState(false);

  return (
    <div className="cc-surface-glass w-full max-w-[300px] rounded-[16px] p-4 sm:w-[292px]">
      {/* Card header */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-1.5">
          <h2 className="text-[12.5px] font-medium leading-none tracking-[0.005em] text-[var(--text-secondary)]">
            Health Score
          </h2>
          <button
            type="button"
            aria-label="About health score"
            title="Composite score across active fleet telemetry"
            className="text-[var(--text-muted)] transition-colors duration-150 hover:text-[var(--text-secondary)] cursor-pointer"
          >
            <Info className="h-3.5 w-3.5" strokeWidth={1.6} />
          </button>
        </div>

        {/* Period dropdown */}
        <div className="relative">
          <button
            type="button"
            aria-haspopup="listbox"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((prev) => !prev)}
            className="inline-flex h-[26px] items-center gap-1 rounded-[8px] border border-[var(--border)] bg-[var(--surface-2)] px-2 text-[11px] font-medium text-[var(--text-secondary)] transition-all duration-150 hover:border-[var(--border-strong)] hover:bg-[var(--surface-3)] hover:text-[var(--text-primary)] cursor-pointer"
          >
            <span>{period}</span>
            <ChevronDown
              className={`h-3 w-3 text-[var(--text-muted)] transition-transform duration-150 ${
                menuOpen ? "rotate-180" : ""
              }`}
              strokeWidth={1.7}
            />
          </button>
          {menuOpen ? (
            <ul
              role="listbox"
              aria-label="Health score period"
              className="absolute right-0 top-[calc(100%+6px)] z-20 min-w-[116px] overflow-hidden rounded-[10px] border border-[var(--border-strong)] bg-[var(--surface-2)] p-1 shadow-[var(--shadow-panel)]"
            >
              {PERIOD_OPTIONS.map((option) => (
                <li key={option} role="option" aria-selected={period === option}>
                  <button
                    type="button"
                    onClick={() => {
                      setPeriod(option);
                      setMenuOpen(false);
                    }}
                    className={`flex w-full items-center rounded-[6px] px-2 py-1.5 text-left text-[11px] transition-colors duration-150 cursor-pointer ${
                      period === option
                        ? "bg-[var(--surface-active)] text-[var(--text-primary)]"
                        : "text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]"
                    }`}
                  >
                    {option}
                  </button>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      </div>

      {/* Primary KPI */}
      <div className="mt-4 flex items-baseline gap-2">
        <span className="tabular-nums text-[44px] font-normal leading-none tracking-[-0.04em] text-[var(--text-primary)]">
          {data.score}
          <span className="ml-0.5 text-[24px] font-normal text-[var(--text-secondary)]">
            %
          </span>
        </span>
        <span className="inline-flex items-center gap-0.5 rounded-full border border-[var(--status-success-border)] bg-[var(--status-success-soft)] px-1.5 py-0.5 tabular-nums text-[10.5px] font-medium leading-none text-[#6bd1a2]">
          <ArrowUpRight className="h-3 w-3" strokeWidth={1.9} aria-hidden="true" />
          <span>{data.delta}</span>
        </span>
      </div>

      {/* Segmented horizontal health bar */}
      <div
        role="img"
        aria-label={`Fleet health distribution: ${data.healthy} healthy, ${data.warning} warning, ${data.critical} critical`}
        className="mt-4 flex h-[7px] w-full items-stretch gap-[3px] overflow-hidden rounded-full bg-white/[0.04] p-[1px]"
      >
        <span className="cc-seg-healthy h-full rounded-l-full rounded-r-[2px] bg-[#d9dde1]/85" />
        <span className="cc-seg-warning h-full rounded-[2px] bg-[var(--status-warning)]" />
        <span className="cc-seg-critical h-full rounded-l-[2px] rounded-r-full bg-[var(--status-critical)]" />
      </div>

      {/* Compact legend */}
      <div className="mt-3.5 grid grid-cols-3 gap-2 border-b border-[var(--border-subtle)] pb-3.5">
        <LegendItem
          label="Healthy"
          value={data.healthy}
          dotClass="bg-[#d9dde1]/85"
        />
        <LegendItem
          label="Warning"
          value={data.warning}
          dotClass="bg-[var(--status-warning)]"
        />
        <LegendItem
          label="Critical"
          value={data.critical}
          dotClass="bg-[var(--status-critical)]"
        />
      </div>

      {/* Card footer action */}
      <button
        type="button"
        onClick={onSeeAllAssets}
        className="mt-3 inline-flex h-[32px] w-full items-center justify-between rounded-[9px] border border-[var(--border)] bg-[var(--surface-2)] px-3 text-[11.5px] font-medium text-[var(--text-secondary)] transition-all duration-150 hover:border-[var(--border-strong)] hover:bg-[var(--surface-3)] hover:text-[var(--text-primary)] cursor-pointer"
      >
        <span>See all assets</span>
        <ArrowUpRight className="h-3.5 w-3.5 text-[var(--text-muted)]" strokeWidth={1.6} />
      </button>
    </div>
  );
}

function LegendItem({
  label,
  value,
  dotClass,
}: {
  label: string;
  value: number;
  dotClass: string;
}) {
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-1.5 text-[10.5px] leading-none text-[var(--text-muted)]">
        <span aria-hidden="true" className={`h-1.5 w-1.5 shrink-0 rounded-full ${dotClass}`} />
        <span>{label}</span>
      </div>
      <span className="tabular-nums pl-3 text-[13px] font-medium leading-none text-[var(--text-primary)]">
        {value}
      </span>
    </div>
  );
}
