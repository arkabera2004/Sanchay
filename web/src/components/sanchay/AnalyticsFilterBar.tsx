"use client";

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

/** Shared Depot/Family/Criticality/Period filter bar for every
 * analytics page - kept in the URL so a filtered view is a plain
 * shareable link, same pattern as ItemsFilterBar. */
export function AnalyticsFilterBar() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  function updateParam(key: string, value: string) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set(key, value);
    else params.delete(key);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  const hasFilters = searchParams.get("depot") || searchParams.get("family") || searchParams.get("criticality") || searchParams.get("months");

  return (
    <div className="flex items-center gap-2 flex-wrap">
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
      {hasFilters ? (
        <button className="btn-secondary" onClick={() => router.push(pathname)}>
          Clear filters
        </button>
      ) : null}
    </div>
  );
}
