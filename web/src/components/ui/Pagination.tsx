"use client";

import Link from "next/link";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { Select } from "@/components/ui/Select";

const PAGE_SIZE_OPTIONS = [
  { value: "10", label: "10 rows" },
  { value: "25", label: "25 rows" },
  { value: "50", label: "50 rows" },
];

/** U9 - every paginated table shows "Showing 1-10 of 1,915" (Indian
 * number format) and a rows-per-page Select (10/25/50), both kept in
 * the URL. Builds Previous/Next/page-size hrefs itself straight off
 * the current URL's own searchParams (same approach as SortTh) -
 * a function prop here would cross the Server->Client Component
 * boundary and 500 ("Functions cannot be passed directly to Client
 * Components", React error #441). `pageSizeParam` namespaces the
 * rows-per-page URL param for a page with more than one
 * independently-paginated table, same convention as SortTh's
 * `paramPrefix`. */
export function Pagination({
  total,
  page,
  pageSize,
  pageSizeParam = "page_size",
}: {
  total: number;
  page: number;
  pageSize: number;
  pageSizeParam?: string;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  if (total === 0) return null;
  const start = (page - 1) * pageSize + 1;
  const end = Math.min(page * pageSize, total);

  function hrefForPage(targetPage: number): string {
    const params = new URLSearchParams(searchParams.toString());
    params.set("page", String(targetPage));
    return `${pathname}?${params.toString()}`;
  }

  function changePageSize(value: string) {
    const params = new URLSearchParams(searchParams.toString());
    params.set(pageSizeParam, value);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  }

  return (
    <div className="flex items-center justify-between gap-2">
      <p className="ts-small text-muted">
        Showing {start.toLocaleString("en-IN")}-{end.toLocaleString("en-IN")} of {total.toLocaleString("en-IN")}
      </p>
      <div className="flex items-center gap-2">
        <Select placeholder="10 rows" ariaLabel="Rows per page" value={String(pageSize)} onChange={changePageSize} options={PAGE_SIZE_OPTIONS} />
        {page > 1 ? (
          <Link className="btn-secondary" href={hrefForPage(page - 1)}>
            Previous
          </Link>
        ) : null}
        {end < total ? (
          <Link className="btn-secondary" href={hrefForPage(page + 1)}>
            Next
          </Link>
        ) : null}
      </div>
    </div>
  );
}
