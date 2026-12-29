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
  sortParamPrefix = "",
}: {
  page: string;
  table: string;
  filters: { depot?: string; family?: string; criticality?: string; months?: string; [key: string]: string | undefined };
  /** Matches the SortTh paramPrefix for this table, when a page has more
   * than one independently-sortable table (see Inventory health). */
  sortParamPrefix?: string;
}) {
  const url = new URL(`/sanchay/analytics/${page}/export`, sanchayProduct.apiBase);
  url.searchParams.set("table", table);
  if (filters.depot) url.searchParams.set("depot", filters.depot);
  if (filters.family) url.searchParams.set("family", filters.family);
  if (filters.criticality) url.searchParams.set("criticality", filters.criticality);
  if (filters.months) url.searchParams.set("months", filters.months);
  if (filters.q) url.searchParams.set("q", filters.q);
  const sort = filters[sortParamPrefix ? `${sortParamPrefix}_sort` : "sort"];
  const dir = filters[sortParamPrefix ? `${sortParamPrefix}_dir` : "dir"];
  if (sort) url.searchParams.set("sort", sort);
  if (dir) url.searchParams.set("dir", dir);

  return (
    <a href={url.toString()} className="btn-secondary" target="_blank" rel="noopener noreferrer">
      Export CSV
    </a>
  );
}
