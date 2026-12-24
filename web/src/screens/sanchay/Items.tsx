import Link from "next/link";
import { depotName, formatQtyIndian } from "@/lib/format";
import type { ItemsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { Sparkline } from "@/components/ui/Sparkline";
import { CoverBar } from "@/components/ui/CoverBar";
import { ItemsFilterBar } from "@/components/sanchay/ItemsFilterBar";
import { TableKeyNav } from "@/components/ui/TableKeyNav";
import { AppIcon } from "@/components/ui/icons";

function confidenceTone(band: string): "pass" | "amber" | "fail" {
  if (band === "High") return "pass";
  if (band === "Medium") return "amber";
  return "fail";
}

type ItemsQuery = { page: number; page_size: number; q?: string; depot?: string; pattern?: string; criticality?: string };

export function Items({ data, query }: { data: ItemsOut; query: ItemsQuery }) {
  const totalPages = Math.max(1, Math.ceil(data.total / data.page_size));
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Items</h1>
          <p className="text-body mt-1">{data.total.toLocaleString("en-IN")} item-depot pairs</p>
        </div>
      </div>

      <ItemsFilterBar />

      {data.total === 0 ? (
        <div className="card p-10 flex flex-col items-center gap-2 text-center">
          <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
            <AppIcon name="search" className="w-5 h-5 text-muted" />
          </span>
          <p className="font-semibold">
            {query.q ? `No item matches ${query.q}${query.depot ? ` at ${depotName(query.depot)}` : ""}` : "No item matches these filters"}
          </p>
          <p className="text-muted ts-body">The PL number may be held at another depot, or isn&apos;t in the item families brought in yet.</p>
          <div className="flex gap-2 mt-2">
            {query.depot ? (
              <Link href={hrefForPage({ ...query, depot: undefined }, 1)} className="btn-secondary">
                Search all depots
              </Link>
            ) : null}
            <Link href="/items" className="btn-secondary">
              Clear filters
            </Link>
            <Link href="/sources" className="text-action ts-body font-medium flex items-center px-2">
              Ask to add this item
            </Link>
          </div>
        </div>
      ) : (
        <>
      <TableKeyNav containerId="items-table" />
      <div className="card overflow-hidden" id="items-table">
        <table className="w-full ts-body">
          <thead>
            <tr className="bg-surface ts-table-header text-muted text-left">
              <th className="px-4 h-9 font-semibold">Item and PL number</th>
              <th className="px-4 h-9 font-semibold">Depot</th>
              <th className="px-4 h-9 font-semibold">Pattern</th>
              <th className="px-4 h-9 font-semibold text-right">Forecast a month</th>
              <th className="px-4 h-9 font-semibold text-right">AAC on record</th>
              <th className="px-4 h-9 font-semibold text-right">Proposed AAC</th>
              <th className="px-4 h-9 font-semibold text-right">Safety stock</th>
              <th className="px-4 h-9 font-semibold">Cover</th>
              <th className="px-4 h-9 font-semibold">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {data.rows.map((row) => (
              <tr
                key={`${row.pl_number}|${row.depot_code}`}
                data-row-href={`/items/${encodeURIComponent(row.pl_number)}/${row.depot_code}`}
                className="border-t border-line hover:bg-surface-2"
              >
                <td className="px-4 py-2.5">
                  <Link href={`/items/${encodeURIComponent(row.pl_number)}/${row.depot_code}`} className="hover:underline">
                    {row.description}
                  </Link>
                  <div className="text-muted ts-small">PL {row.pl_number}</div>
                </td>
                <td className="px-4 py-2.5">{depotName(row.depot_code)}</td>
                <td className="px-4 py-2.5">
                  <Chip>{row.pattern}</Chip>
                </td>
                <td className="px-4 py-2.5 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <Sparkline values={row.sparkline} />
                    {formatQtyIndian(row.forecast_next_month)}
                  </div>
                </td>
                <td className="px-4 py-2.5 text-right">{row.aac_on_record ? formatQtyIndian(row.aac_on_record) : "n/a"}</td>
                <td className="px-4 py-2.5 text-right">
                  {formatQtyIndian(row.proposed_aac)}{" "}
                  <span
                    className={
                      row.aac_on_record == null
                        ? "text-pass"
                        : row.aac_change_pct != null && Math.abs(row.aac_change_pct) >= 0.1
                          ? "text-amber"
                          : "text-muted"
                    }
                  >
                    {row.aac_on_record == null
                      ? "New"
                      : row.aac_change_pct != null
                        ? `${row.aac_change_pct > 0 ? "+" : ""}${(row.aac_change_pct * 100).toFixed(0)}%`
                        : null}
                  </span>
                </td>
                <td className="px-4 py-2.5 text-right">{row.safety_stock.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</td>
                <td className="px-4 py-2.5">
                  <CoverBar days={row.days_of_cover} />
                </td>
                <td className="px-4 py-2.5">
                  <Chip tone={confidenceTone(row.confidence_band)}>{row.confidence_band}</Chip>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between ts-small text-muted">
        <span>
          {(data.page - 1) * data.page_size + 1} to {Math.min(data.page * data.page_size, data.total)} of {data.total.toLocaleString("en-IN")}
        </span>
        <div className="flex gap-2">
          {query.page > 1 ? (
            <Link className="btn-secondary" href={hrefForPage(query, query.page - 1)}>
              Previous
            </Link>
          ) : null}
          {query.page < totalPages ? (
            <Link className="btn-secondary" href={hrefForPage(query, query.page + 1)}>
              Next
            </Link>
          ) : null}
        </div>
      </div>
        </>
      )}
    </div>
  );
}

function hrefForPage(query: ItemsQuery, page: number): string {
  const params = new URLSearchParams();
  if (query.q) params.set("q", query.q);
  if (query.depot) params.set("depot", query.depot);
  if (query.pattern) params.set("pattern", query.pattern);
  if (query.criticality) params.set("criticality", query.criticality);
  params.set("page", String(page));
  return `/items?${params.toString()}`;
}
