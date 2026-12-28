"use client";

import { useRouter, usePathname, useSearchParams } from "next/navigation";

type SortDir = "asc" | "desc";

/** A clickable table header that sorts server-side by updating the
 * URL's sort/dir params (page reset to 1) - the page's own GET request
 * re-fetches already sorted, paginated rows, so sorting never only
 * covers the current page.
 *
 * `paramPrefix` namespaces the URL params for a page with more than
 * one independently-sortable table (e.g. Inventory health's top
 * surplus uses plain sort/dir, its non-moving table uses
 * non_moving_sort/non_moving_dir) so the two don't stomp on each
 * other. */
export function SortTh({
  label,
  sortKey,
  align = "left",
  paramPrefix = "",
}: {
  label: string;
  sortKey: string;
  align?: "left" | "right";
  paramPrefix?: string;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const sortParam = paramPrefix ? `${paramPrefix}_sort` : "sort";
  const dirParam = paramPrefix ? `${paramPrefix}_dir` : "dir";

  const activeSort = searchParams.get(sortParam);
  const activeDir = (searchParams.get(dirParam) as SortDir | null) ?? "asc";
  const active = activeSort === sortKey;
  // First click on a column sorts biggest/most-relevant first; a second
  // click on the same column flips it.
  const nextDir: SortDir = active ? (activeDir === "desc" ? "asc" : "desc") : "desc";

  function onClick() {
    const params = new URLSearchParams(searchParams.toString());
    params.set(sortParam, sortKey);
    params.set(dirParam, nextDir);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <th className={`py-2 px-2 font-semibold ${align === "right" ? "text-right" : ""}`}>
      <button
        type="button"
        onClick={onClick}
        className={`inline-flex items-center gap-1 hover:text-ink ${align === "right" ? "flex-row-reverse" : ""}`}
      >
        {label}
        <span className="text-[9px] w-2.5 inline-block text-action">{active ? (activeDir === "asc" ? "▲" : "▼") : ""}</span>
      </button>
    </th>
  );
}
