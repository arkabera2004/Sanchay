"use client";

import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { Select } from "@/components/ui/Select";
import { depotName } from "@/lib/format";

const DEPOTS = ["WD-A", "WD-B", "WD-C", "WD-D", "WD-E", "WD-F", "WD-G", "WD-H", "WD-I", "WD-J", "WD-K", "WD-L"];

export function ProposalsDepotFilter() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  function updateDepot(value: string) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set("depot", value);
    else params.delete("depot");
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <Select
      ariaLabel="Filter by depot"
      placeholder="Depot: All"
      value={searchParams.get("depot") ?? ""}
      onChange={updateDepot}
      options={DEPOTS.map((d) => ({ value: d, label: depotName(d) }))}
    />
  );
}
