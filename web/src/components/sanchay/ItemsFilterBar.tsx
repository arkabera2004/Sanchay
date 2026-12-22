"use client";

import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Select } from "@/components/ui/Select";
import { depotName } from "@/lib/format";

const DEPOTS = ["WD-A", "WD-B", "WD-C", "WD-D", "WD-E", "WD-F", "WD-G", "WD-H", "WD-I", "WD-J", "WD-K", "WD-L"];
const PATTERNS = ["Steady", "Seasonal", "Lumpy", "New"];
const CRITICALITIES = ["safety", "vital", "essential", "desirable"];

export function ItemsFilterBar() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [q, setQ] = useState(searchParams.get("q") ?? "");
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  function updateParam(key: string, value: string) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set(key, value);
    else params.delete(key);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => updateParam("q", q), 250);
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  const hasFilters = searchParams.get("q") || searchParams.get("depot") || searchParams.get("pattern") || searchParams.get("criticality");

  return (
    <div className="flex gap-2">
      <input
        placeholder="PL number or item name"
        className="flex-1 h-9 px-3 rounded-md border border-line ts-body"
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      <Select
        placeholder="Depot: All"
        value={searchParams.get("depot") ?? ""}
        onChange={(v) => updateParam("depot", v)}
        options={DEPOTS.map((d) => ({ value: d, label: depotName(d) }))}
      />
      <Select
        placeholder="Pattern: All"
        value={searchParams.get("pattern") ?? ""}
        onChange={(v) => updateParam("pattern", v)}
        options={PATTERNS.map((p) => ({ value: p, label: p }))}
      />
      <Select
        placeholder="Criticality: All"
        value={searchParams.get("criticality") ?? ""}
        onChange={(v) => updateParam("criticality", v)}
        options={CRITICALITIES.map((c) => ({ value: c, label: c }))}
      />
      {hasFilters ? (
        <button className="btn-secondary" onClick={() => router.push(pathname)}>
          Clear filters
        </button>
      ) : null}
    </div>
  );
}
