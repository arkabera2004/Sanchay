"use client";

import * as React from "react";
import { ArrowUpRight, ChevronDown, Info } from "../icons";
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
    <div className="cc-surface-floating w-full max-w-[304px] rounded-[16px] p-4 sm:w-[296px]">
      {/* Card header */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-1.5">
          <h2 className="cc-type-label-md text-cc-secondary">
            Health Score
          </h2>
          <button
            type="button"
            aria-label="About health score"
            title="Composite score across active fleet telemetry"
            className="text-cc-icon-tertiary transition-colors duration-150 hover:text-cc-icon-secondary cursor-pointer"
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
            className="cc-type-caption inline-flex h-[26px] items-center gap-1 rounded-[8px] border border-cc-muted bg-cc-raised px-2 font-medium text-cc-secondary transition-colors duration-150 hover:border-cc-default hover:bg-cc-raised-2 hover:text-cc-primary cursor-pointer"
          >
            <span>{period}</span>
            <ChevronDown
              className={`h-3 w-3 text-cc-icon-tertiary transition-transform duration-150 ${
                menuOpen ? "rotate-180" : ""
              }`}
              strokeWidth={1.7}
            />
          </button>
          {menuOpen ? (
            <ul
              role="listbox"
              aria-label="Health score period"
              className="absolute right-0 top-[calc(100%+6px)] z-20 min-w-[116px] overflow-hidden rounded-[10px] border border-cc-default bg-cc-raised-2 p-1"
            >
              {PERIOD_OPTIONS.map((option) => (
                <li key={option} role="option" aria-selected={period === option}>
                  <button
                    type="button"
                    onClick={() => {
                      setPeriod(option);
                      setMenuOpen(false);
                    }}
                    className={`cc-type-caption flex w-full items-center rounded-[6px] px-2 py-1.5 text-left transition-colors duration-150 cursor-pointer ${
                      period === option
                        ? "bg-cc-action-secondary-hover text-cc-primary"
                        : "text-cc-secondary hover:bg-cc-action-tertiary-hover hover:text-cc-primary"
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

      {/* Primary KPI (Michroma display metric) */}
      <div className="mt-4 flex items-baseline gap-2.5">
        <span className="cc-type-display-metric text-cc-primary">
          {data.score}
          <span className="ml-0.5 text-[20px] text-cc-secondary">%</span>
        </span>
        <span className="cc-type-caption inline-flex items-center gap-0.5 rounded-full border border-cc-success-stroke bg-cc-success-bg px-1.5 py-0.5 tabular-nums font-medium leading-none text-cc-success">
          <ArrowUpRight className="h-3 w-3 text-cc-success-icon" strokeWidth={1.9} aria-hidden="true" />
          <span>{data.delta}</span>
        </span>
      </div>

      {/* Segmented horizontal health bar */}
      <div
        role="img"
        aria-label={`Fleet health distribution: ${data.healthy} healthy, ${data.warning} warning, ${data.critical} critical`}
        className="mt-4 flex h-[7px] w-full items-stretch gap-[3px] overflow-hidden rounded-full bg-cc-raised p-[1px]"
      >
        <span className="cc-seg-healthy h-full rounded-l-full rounded-r-[2px] bg-cc-secondary" />
        <span className="cc-seg-warning h-full rounded-[2px] bg-cc-warning-icon" />
        <span className="cc-seg-critical h-full rounded-l-[2px] rounded-r-full bg-cc-error-icon" />
      </div>

      {/* Compact legend */}
      <div className="mt-3.5 grid grid-cols-3 gap-2 border-b border-cc-muted pb-3.5">
        <LegendItem label="Healthy" value={data.healthy} dotClass="bg-cc-secondary" />
        <LegendItem label="Warning" value={data.warning} dotClass="bg-cc-warning-icon" />
        <LegendItem label="Critical" value={data.critical} dotClass="bg-cc-error-icon" />
      </div>

      {/* Card footer action */}
      <button
        type="button"
        onClick={onSeeAllAssets}
        className="cc-type-label-sm mt-3 inline-flex h-[32px] w-full items-center justify-between rounded-[9px] border border-cc-muted bg-cc-action-secondary px-3 text-cc-action-secondary-content transition-colors duration-150 hover:border-cc-default hover:bg-cc-action-secondary-hover cursor-pointer"
      >
        <span>See all assets</span>
        <ArrowUpRight className="h-3.5 w-3.5 text-cc-icon-tertiary" strokeWidth={1.6} />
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
      <div className="cc-type-caption flex items-center gap-1.5 leading-none text-cc-tertiary">
        <span aria-hidden="true" className={`h-1.5 w-1.5 shrink-0 rounded-full ${dotClass}`} />
        <span>{label}</span>
      </div>
      <span className="cc-type-label-md tabular-nums pl-3 leading-none text-cc-primary">
        {value}
      </span>
    </div>
  );
}
