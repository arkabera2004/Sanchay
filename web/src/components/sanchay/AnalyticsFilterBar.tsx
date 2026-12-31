"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { Select } from "@/components/ui/Select";
import { depotName } from "@/lib/format";

const DEPOTS = ["WD-A", "WD-B", "WD-C", "WD-D", "WD-E", "WD-F", "WD-G", "WD-H", "WD-I", "WD-J", "WD-K", "WD-L"];
const FAMILIES = [
  "Bearings", "Bogie frames", "Brake gear", "Couplers", "Elastomeric parts", "Electrical parts",
  "Fasteners", "Hoses and pipes", "Pivot and liner parts", "Springs", "Underframe parts", "Wear parts",
];
const CRITICALITIES = ["safety", "vital", "essential", "desirable"];
const PERIODS = [
  { value: "12", label: "Last 12 months" },
  { value: "24", label: "Last 24 months" },
  { value: "36", label: "Last 36 months" },
];

const CHIP_LABELS: Record<string, (v: string) => string> = {
  depot: (v) => `Depot: ${depotName(v)}`,
  family: (v) => `Family: ${v}`,
  criticality: (v) => `Criticality: ${v.charAt(0).toUpperCase() + v.slice(1)}`,
  months: (v) => `Period: last ${v} months`,
  q: (v) => `Search: "${v}"`,
};
const CHIP_KEYS = ["q", "depot", "family", "criticality", "months"];

/** Shared Depot/Family/Criticality/Period/Search filter bar for every
 * analytics page - kept in the URL so a filtered view is a plain
 * shareable link. Sticks to the top of the content while scrolling
 * (U2) so filters stay reachable on a long page. */
export function AnalyticsFilterBar() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [q, setQ] = useState(searchParams.get("q") ?? "");
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [stuck, setStuck] = useState(false);
  const sentinelRef = useRef<HTMLDivElement | null>(null);

  // A sticky element has no CSS way to tell it's actually stuck - watch a
  // 1px sentinel placed right above it instead: once the sentinel scrolls
  // out of view, the bar has hit the top and is covering content.
  useEffect(() => {
    const el = sentinelRef.current;
    if (!el) return;
    const observer = new IntersectionObserver(([entry]) => setStuck(!entry.isIntersecting), { threshold: 1 });
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  function updateParam(key: string, value: string) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set(key, value);
    else params.delete(key);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => {
      if (q !== (searchParams.get("q") ?? "")) updateParam("q", q);
    }, 250);
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  const activeChips = CHIP_KEYS.map((key) => {
    const value = searchParams.get(key);
    return value ? { key, value, label: CHIP_LABELS[key](value) } : null;
  }).filter((c): c is { key: string; value: string; label: string } => c !== null);

  function removeChip(key: string) {
    if (key === "q") setQ("");
    updateParam(key, "");
  }

  function clearAll() {
    setQ("");
    router.push(pathname);
  }

  return (
    <>
    <div ref={sentinelRef} className="h-px -mb-px" />
    <div
      className={`sticky top-0 z-10 bg-surface -mx-8 px-8 pt-1 pb-2 flex flex-col gap-2 border-b border-line ${stuck ? "shadow-sm" : ""}`}
    >
      <div className="flex items-center gap-2 flex-wrap">
        <input
          placeholder="PL number or item name"
          aria-label="Search by PL number or item name"
          className="h-9 px-3 rounded-md border border-line ts-body w-56"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <Select
          placeholder="Depot: All"
          ariaLabel="Filter by depot"
          value={searchParams.get("depot") ?? ""}
          onChange={(v) => updateParam("depot", v)}
          options={DEPOTS.map((d) => ({ value: d, label: depotName(d) }))}
        />
        <Select
          placeholder="Family: All"
          ariaLabel="Filter by item family"
          value={searchParams.get("family") ?? ""}
          onChange={(v) => updateParam("family", v)}
          options={FAMILIES.map((f) => ({ value: f, label: f }))}
        />
        <Select
          placeholder="Criticality: All"
          ariaLabel="Filter by criticality"
          value={searchParams.get("criticality") ?? ""}
          onChange={(v) => updateParam("criticality", v)}
          options={CRITICALITIES.map((c) => ({ value: c, label: c.charAt(0).toUpperCase() + c.slice(1) }))}
        />
        <Select
          placeholder="Last 12 months"
          ariaLabel="Filter by period"
          value={searchParams.get("months") ?? ""}
          onChange={(v) => updateParam("months", v)}
          options={PERIODS}
        />
      </div>
      {activeChips.length > 0 ? (
        <div className="flex items-center gap-2 flex-wrap">
          {activeChips.map((chip) => (
            <button
              key={chip.key}
              onClick={() => removeChip(chip.key)}
              className="flex items-center gap-1.5 h-7 px-2.5 rounded-full bg-action-bg text-action ts-small font-medium hover:opacity-80"
            >
              {chip.label}
              <span aria-hidden="true">✕</span>
            </button>
          ))}
          <button className="ts-small text-muted hover:text-ink underline" onClick={clearAll}>
            Clear filters
          </button>
        </div>
      ) : null}
    </div>
    </>
  );
}
