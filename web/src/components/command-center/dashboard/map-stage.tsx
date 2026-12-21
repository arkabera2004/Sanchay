import * as React from "react";
import { Crosshair, Layers, Minus, Plus } from "lucide-react";
import { IconButton } from "../ui/icon-button";

export interface MapStageProps {
  children?: React.ReactNode;
  activeAsset?: string;
  activeLocation?: string;
}

/**
 * MapStage reserves the exact proportions and dark surface atmosphere for a future
 * Mapbox / vector map integration while keeping the Health Score overlay docked
 * cleanly in the upper-left corner.
 */
export function MapStage({
  children,
  activeAsset = "SIM-0001",
  activeLocation = "M7 Highway, KM 45",
}: MapStageProps) {
  return (
    <section
      aria-label="Fleet telemetry map stage"
      className="relative min-h-[340px] overflow-hidden rounded-[16px] border border-[var(--border)] cc-map-backdrop pb-12 sm:min-h-[364px] sm:pb-0 lg:min-h-[376px]"
    >
      {/* Subtle monochrome vector corridor layer ready to be replaced by Mapbox */}
      <svg
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 h-full w-full opacity-[0.42]"
        viewBox="0 0 1200 500"
        preserveAspectRatio="xMidYMid slice"
        fill="none"
      >
        <g stroke="rgba(255,255,255,0.085)" strokeWidth="1">
          <path d="M-40 370 C 180 340, 320 260, 520 270 C 700 280, 860 155, 1240 130" />
          <path d="M120 -20 C 210 120, 340 190, 510 215 C 680 240, 760 350, 920 520" />
          <path d="M360 -20 C 420 140, 540 240, 620 520" strokeDasharray="3 7" />
          <path d="M-20 140 C 220 185, 420 110, 670 150 C 900 186, 1020 270, 1220 250" />
          <path d="M560 520 C 740 410, 910 340, 1220 390" strokeDasharray="2 6" />
        </g>

        {/* Primary highway highlight corridor */}
        <path
          d="M280 460 C 460 370, 620 300, 760 220 C 875 154, 1010 120, 1210 96"
          stroke="rgba(255,255,255,0.16)"
          strokeWidth="2"
        />

        {/* Subtle topographic rings around active incident */}
        <circle cx="760" cy="220" r="34" stroke="rgba(229,72,77,0.22)" strokeWidth="1" />
        <circle cx="760" cy="220" r="68" stroke="rgba(229,72,77,0.1)" strokeWidth="1" strokeDasharray="4 6" />
        <circle cx="760" cy="220" r="108" stroke="rgba(255,255,255,0.045)" strokeWidth="1" />

        {/* Muted background fleet nodes */}
        <g fill="rgba(255,255,255,0.34)">
          <circle cx="520" cy="270" r="3" />
          <circle cx="640" cy="195" r="2.5" />
          <circle cx="885" cy="148" r="2.5" />
          <circle cx="945" cy="285" r="3" />
          <circle cx="690" cy="368" r="2.5" />
          <circle cx="1040" cy="192" r="2.5" />
          <circle cx="835" cy="340" r="2.5" />
        </g>

        {/* Restrained warning fleet markers */}
        <g>
          <circle cx="595" cy="146" r="8" fill="rgba(224,138,47,0.14)" />
          <circle cx="595" cy="146" r="3.2" fill="#e08a2f" />
          <circle cx="910" cy="236" r="8" fill="rgba(224,138,47,0.14)" />
          <circle cx="910" cy="236" r="3.2" fill="#e08a2f" />
        </g>

        {/* Subtle sector grid labels */}
        <g fill="rgba(255,255,255,0.18)" fontSize="9.5" letterSpacing="0.14em">
          <text x="532" y="92">SECTOR 04-N</text>
          <text x="955" y="102">M7 CORRIDOR</text>
          <text x="915" y="420">47.4979° N · 19.0402° E</text>
        </g>
      </svg>

      {/* Vignette to blend map edges seamlessly into the command-center shell */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-gradient-to-b from-black/15 via-transparent to-black/45"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-gradient-to-r from-black/35 via-transparent to-black/25"
      />

      {/* Focused critical incident pin positioned in the clear right-center area */}
      <div className="pointer-events-none absolute left-[58%] top-[44%] hidden -translate-x-1/2 -translate-y-1/2 sm:flex sm:items-center sm:gap-2.5 md:left-[63%]">
        <span className="relative flex h-4 w-4 items-center justify-center">
          <span className="absolute inline-flex h-full w-full rounded-full bg-[var(--status-critical)] opacity-35" />
          <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-[var(--status-critical)] ring-2 ring-black/70" />
        </span>
        <div className="rounded-[10px] border border-[var(--status-critical-border)] bg-[rgba(14,16,18,0.88)] px-2.5 py-1.5 backdrop-blur-md">
          <div className="flex items-center gap-1.5 text-[11px] font-medium leading-none tracking-[0.01em] text-[var(--text-primary)] tabular-nums">
            <span>{activeAsset}</span>
            <span className="text-[10px] font-normal text-[#f28185]">Critical</span>
          </div>
          <div className="mt-1 text-[10px] leading-none text-[var(--text-tertiary)]">
            {activeLocation}
          </div>
        </div>
      </div>

      {/* Floating overlay slot (Health Score card sits here) */}
      <div className="relative z-10 p-3.5 sm:p-4 lg:p-5">{children}</div>

      {/* Bottom-left minimal map readiness label */}
      <div className="pointer-events-none absolute bottom-3.5 left-4 z-10 hidden items-center gap-2 rounded-full border border-[var(--border)] bg-[rgba(12,14,16,0.72)] px-2.5 py-1 text-[10.5px] text-[var(--text-muted)] backdrop-blur-sm sm:flex">
        <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-[var(--status-success)] opacity-80" />
        <span>Live telemetry grid</span>
        <span aria-hidden="true" className="text-[var(--border-highlight)]">·</span>
        <span className="tabular-nums">300 units</span>
      </div>

      {/* Bottom-right map control cluster (horizontal row on mobile so it never crowds Health Score) */}
      <div className="absolute bottom-3 right-3 z-10 flex flex-row items-center gap-1.5 sm:bottom-4 sm:right-4 sm:flex-col">
        <div className="flex flex-row overflow-hidden rounded-[10px] border border-[var(--border)] bg-[rgba(16,18,20,0.86)] backdrop-blur-md sm:flex-col">
          <IconButton
            size="sm"
            variant="ghost"
            shape="rounded"
            aria-label="Zoom in map"
            className="rounded-none border-r border-[var(--border-subtle)] sm:border-b sm:border-r-0"
          >
            <Plus className="h-3.5 w-3.5" strokeWidth={1.7} />
          </IconButton>
          <IconButton
            size="sm"
            variant="ghost"
            shape="rounded"
            aria-label="Zoom out map"
            className="rounded-none"
          >
            <Minus className="h-3.5 w-3.5" strokeWidth={1.7} />
          </IconButton>
        </div>
        <IconButton
          size="sm"
          variant="surface"
          shape="rounded"
          aria-label="Recenter map"
          className="bg-[rgba(16,18,20,0.86)] backdrop-blur-md"
        >
          <Crosshair className="h-3.5 w-3.5" strokeWidth={1.6} />
        </IconButton>
        <IconButton
          size="sm"
          variant="surface"
          shape="rounded"
          aria-label="Toggle map layers"
          className="bg-[rgba(16,18,20,0.86)] backdrop-blur-md"
        >
          <Layers className="h-3.5 w-3.5" strokeWidth={1.6} />
        </IconButton>
      </div>
    </section>
  );
}
