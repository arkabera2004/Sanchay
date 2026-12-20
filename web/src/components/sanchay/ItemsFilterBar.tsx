"use client";

import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";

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
        className="flex-1 h-9 px-3 rounded-md border border-line text-[13px]"
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      <select
        className="h-9 px-2 rounded-md border border-line text-[13px]"
        value={searchParams.get("depot") ?? ""}
        onChange={(e) => updateParam("depot", e.target.value)}
      >
        <option value="">Depot: All</option>
        {DEPOTS.map((d) => (
          <option key={d} value={d}>
            {d}
          </option>
        ))}
      </select>
      <select
        className="h-9 px-2 rounded-md border border-line text-[13px]"
        value={searchParams.get("pattern") ?? ""}
        onChange={(e) => updateParam("pattern", e.target.value)}
      >
        <option value="">Pattern: All</option>
        {PATTERNS.map((p) => (
          <option key={p} value={p}>
            {p}
          </option>
        ))}
      </select>
      <select
        className="h-9 px-2 rounded-md border border-line text-[13px]"
        value={searchParams.get("criticality") ?? ""}
        onChange={(e) => updateParam("criticality", e.target.value)}
      >
        <option value="">Criticality: All</option>
        {CRITICALITIES.map((c) => (
          <option key={c} value={c}>
            {c}
          </option>
        ))}
      </select>
      {hasFilters ? (
        <button className="btn-secondary" onClick={() => router.push(pathname)}>
          Clear filters
        </button>
      ) : null}
    </div>
  );
}
