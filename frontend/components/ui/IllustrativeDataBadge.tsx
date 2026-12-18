"use client";

import { api, type DataStatus } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { AppIcon } from "./AppIcon";
import { Tooltip } from "./Tooltip";

const LABEL_BY_MODE: Record<DataStatus["data_mode"], { label: string; tooltip: string }> = {
  synthetic: { label: "Synthetic demo", tooltip: "Deterministic synthetic data — no real iMMS/UDM records." },
  benchmark: { label: "Benchmark: real car-parts demand", tooltip: "Real intermittent demand series from the Monash car-parts dataset (docs/BENCHMARK.md), not iMMS/UDM data." },
  cris: { label: "CRIS data", tooltip: "Loaded from a real CRIS export via the CSV importer." },
};

/** Data-mode banner — replaces the old static "Illustrative data" badge with
 * the live GET /data-status mode, so the label is never wrong after a real
 * import or a benchmark run. */
export function IllustrativeDataBadge() {
  const { data: status } = useApi(() => api.dataStatus());
  const mode = status?.data_mode ?? "synthetic";
  const { label, tooltip } = LABEL_BY_MODE[mode];

  return (
    <Tooltip label={tooltip}>
      <span className="inline-flex items-center gap-1 rounded-full bg-[var(--feedback-neutral-background)] px-2 py-0.5 text-caption text-neutral">
        <AppIcon name="info" size="xs" />
        {label}
      </span>
    </Tooltip>
  );
}
