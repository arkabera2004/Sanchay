"use client";

import { sanchayProduct } from "@/config/products/sanchay";

/** Builds a link straight to the backend's own CSV export endpoint
 * (GET /sanchay/analytics/{page}/export) carrying the page's current
 * filters - the browser handles the download, no client-side CSV
 * generation. */
export function ExportCsvButton({
  page,
  table,
  filters,
}: {
  page: string;
  table: string;
  filters: { depot?: string; family?: string; criticality?: string; months?: string };
}) {
  const url = new URL(`/sanchay/analytics/${page}/export`, sanchayProduct.apiBase);
  url.searchParams.set("table", table);
  if (filters.depot) url.searchParams.set("depot", filters.depot);
  if (filters.family) url.searchParams.set("family", filters.family);
  if (filters.criticality) url.searchParams.set("criticality", filters.criticality);
  if (filters.months) url.searchParams.set("months", filters.months);

  return (
    <a href={url.toString()} className="btn-secondary" target="_blank" rel="noopener noreferrer">
      Export CSV
    </a>
  );
}
