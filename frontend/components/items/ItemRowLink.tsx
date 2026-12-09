"use client";

import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";

/** Links to the item's worst-cover depot — /items/{pl}/depots is sorted worst-first. */
export function ItemRowLink({ plNumber }: { plNumber: string }) {
  const { data: depots } = useApi(() => api.depotsForItem(plNumber), [plNumber]);
  const worstDepot = depots?.[0]?.depot;

  if (!worstDepot) {
    return <span>{plNumber}</span>;
  }

  return (
    <Link href={`/items/${plNumber}/${worstDepot.code}`} className="hover:underline">
      {plNumber}
    </Link>
  );
}
