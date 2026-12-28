"use client";

import { useMemo, useState } from "react";
import { ChartDataTable } from "./ChartDataTable";
import { Select } from "@/components/ui/Select";
import { resolveValueFormat, type ValueFormat } from "./valueFormat";

const WIDTH = 760;
const HEIGHT = 240;
const PAD_LEFT = 80;
const PAD = 24;
const ALL = "__all__";
const NONE = "__none__";

/** U1's replacement for the old "Monthly issues by family" tangle (a
 * polyline per family, often 12+ at once) - never more than 2 lines:
 * "All families" by default, or one family via the Select, plus an
 * optional dashed "Compare with" line. */
export function IssuesPerMonth({
  byFamilyMonth,
  valueFormat = "qty",
  family: controlledFamily,
  onFamilyChange,
}: {
  byFamilyMonth: { family: string; month: string; qty: number }[];
  valueFormat?: ValueFormat;
  /** Controlled from outside (e.g. "Families at a glance" row click) -
   * falls back to internal state when the parent doesn't pass one. */
  family?: string | null;
  onFamilyChange?: (family: string | null) => void;
}) {
  const formatY = resolveValueFormat(valueFormat);
  const [hoverIndex, setHoverIndex] = useState<number | null>(null);
  const [internalFamily, setInternalFamily] = useState(ALL);
  const family = controlledFamily !== undefined ? controlledFamily ?? ALL : internalFamily;
  const [compareWith, setCompareWith] = useState(NONE);

  const families = useMemo(() => [...new Set(byFamilyMonth.map((p) => p.family))].sort(), [byFamilyMonth]);
  const months = useMemo(() => [...new Set(byFamilyMonth.map((p) => p.month))].sort(), [byFamilyMonth]);

  function seriesFor(key: string): number[] {
    if (key === ALL) {
      return months.map((m) => byFamilyMonth.filter((p) => p.month === m).reduce((sum, p) => sum + p.qty, 0));
    }
    return months.map((m) => byFamilyMonth.find((p) => p.family === key && p.month === m)?.qty ?? 0);
  }

  const mainLabel = family === ALL ? "All families" : family;
  const mainPoints = seriesFor(family);
  const comparePoints = compareWith === NONE ? null : seriesFor(compareWith);

  function selectFamily(v: string) {
    const next = v || ALL;
    setInternalFamily(next);
    if (compareWith === next) setCompareWith(NONE);
    onFamilyChange?.(next === ALL ? null : next);
  }

  if (months.length === 0) {
    return <p className="ts-small text-muted">No data for this period.</p>;
  }

  const allValues = [...mainPoints, ...(comparePoints ?? [])];
  const max = Math.ceil(Math.max(...allValues, 1) * 1.05) || 1;
  const min = 0;
  const xFor = (i: number) => PAD_LEFT + (i / Math.max(months.length - 1, 1)) * (WIDTH - PAD_LEFT - PAD);
  const yFor = (v: number) => HEIGHT - PAD - ((v - min) / (max - min || 1)) * (HEIGHT - PAD * 2);
  const yTicks = [min, max / 2, max];
  const xTickIndices = months.length > 1 ? [...new Set(months.map((_, i) => i).filter((i) => i % 3 === 0 || i === months.length - 1))] : [0];
  const lastIdx = months.length - 1;

  return (
    <div>
      <div className="flex items-center gap-3 mb-3 flex-wrap">
        <Select
          placeholder="Family: All"
          ariaLabel="Line chart family"
          value={family === ALL ? "" : family}
          onChange={selectFamily}
          options={families.map((f) => ({ value: f, label: f }))}
        />
        <Select
          placeholder="Compare with: None"
          ariaLabel="Compare with a second family"
          value={compareWith === NONE ? "" : compareWith}
          onChange={(v) => setCompareWith(v || NONE)}
          options={[{ value: ALL, label: "All families" }, ...families.filter((f) => f !== family)].map((f) => (typeof f === "string" ? { value: f, label: f === ALL ? "All families" : f } : f))}
        />
      </div>
      <div role="img" aria-label="Issues per month" className="relative">
