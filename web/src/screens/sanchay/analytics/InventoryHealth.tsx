import Link from "next/link";
import { depotName, formatMoneyIndian, formatQtyIndian } from "@/lib/format";
import type { InventoryOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { AppIcon } from "@/components/ui/icons";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { LineChart } from "@/components/ui/charts/LineChart";
import { StackedBar } from "@/components/ui/charts/StackedBar";
import { Donut } from "@/components/ui/charts/Donut";
import { SortTh } from "@/components/ui/SortableTable";

const CRITICALITY_COLORS: Record<string, string> = {
  safety: "var(--color-fail)",
  vital: "var(--color-action)",
  essential: "var(--color-violet)",
  desirable: "var(--color-amber)",
};

type InventoryFilters = AnalyticsFilters & { non_moving_sort?: string; non_moving_dir?: string };

function hrefForPage(filters: InventoryFilters, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  if (filters.non_moving_sort) params.set("non_moving_sort", filters.non_moving_sort);
  if (filters.non_moving_dir) params.set("non_moving_dir", filters.non_moving_dir);
  params.set("page", String(page));
  return `/analytics/inventory?${params.toString()}`;
}

function EmptyState() {
  return (
    <div className="card p-10 flex flex-col items-center gap-2 text-center">
      <span className="w-12 h-12 rounded-full bg-surface-2 flex items-center justify-center mb-1">
        <AppIcon name="search" className="w-5 h-5 text-muted" />
      </span>
      <p className="font-semibold">No items match these filters</p>
      <Link href="/analytics/inventory" className="btn-secondary mt-2">
        Clear filters
      </Link>
    </div>
  );
}

export function InventoryHealth({ data, filters, page }: { data: InventoryOut; filters: InventoryFilters; page: number }) {
  const noData = data.stock_value === 0 && data.top_surplus.total === 0 && data.non_moving.total === 0;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Inventory health</h1>
          <p className="text-body mt-1">How much money is in stock, is it the right stock, and where is it stuck.</p>
        </div>
        <ExportCsvButton page="inventory" table="top_surplus" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      {noData ? (
        <EmptyState />
      ) : (
        <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Stock value" value={formatMoneyIndian(data.stock_value)} />
            <StatCard label="Stock turns" value={data.stock_turns.toFixed(1)} subtext="Annual consumption over average stock" />
            <StatCard label="Surplus value" value={formatMoneyIndian(data.surplus_value)} tone={data.surplus_value > 0 ? "fail" : "pass"} />
            <StatCard label="Non-moving value" value={formatMoneyIndian(data.non_moving_value)} tone={data.non_moving_value > 0 ? "fail" : "pass"} />
          </div>

          <div className="grid grid-cols-[2fr_1fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Stock value by month</h2>
              <LineChart
                title="Stock value by month"
                series={[{ label: "Stock value", points: data.stock_value_by_month.map((p) => ({ x: p.month.slice(0, 7), y: p.value })) }]}
                valueFormat="money"
              />
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Healthy, at risk, surplus, non-moving</h2>
              <Donut
                title="Share of stock value by band"
                segments={[
                  { label: "Healthy", value: data.bands.healthy, color: "var(--color-pass)" },
                  { label: "At risk", value: data.bands.at_risk, color: "var(--color-fail)" },
                  { label: "Surplus", value: data.bands.surplus, color: "var(--color-amber)" },
                  { label: "Non-moving", value: data.bands.non_moving, color: "var(--color-violet)" },
                ]}
              />
            </div>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Stock value by depot, by criticality</h2>
            <StackedBar
              title="Stock value by depot, by criticality"
              data={Object.values(
                data.stock_value_by_depot.reduce<Record<string, { label: string; segments: Record<string, number> }>>((acc, r) => {
                  acc[r.depot_code] ??= { label: depotName(r.depot_code), segments: {} };
                  acc[r.depot_code].segments[r.criticality] = r.value;
                  return acc;
                }, {}),
              )}
              segmentKeys={["safety", "vital", "essential", "desirable"]}
              segmentColors={CRITICALITY_COLORS}
              valueFormat="money"
            />
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Top surplus items</h2>
              <ExportCsvButton page="inventory" table="top_surplus" filters={filters} />
            </div>
            {data.top_surplus.rows.length === 0 ? (
              <p className="ts-small text-muted">No surplus items match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" />
                    <SortTh label="Depot" sortKey="depot_code" />
                    <SortTh label="Surplus qty" align="right" sortKey="surplus_qty" />
                    <SortTh label="Value" align="right" sortKey="value" />
                    <SortTh label="Needy depot" sortKey="needy_depot" />
                    <th className="py-2 px-2 font-semibold"></th>
                  </tr>
                </thead>
                <tbody>
                  {data.top_surplus.rows.map((r) => (
                    <tr key={`${r.pl_number}|${r.depot_code}`} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href={`/items/${encodeURIComponent(r.pl_number)}/${r.depot_code}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{depotName(r.depot_code)}</td>
                      <td className="py-2.5 px-2 text-right">{formatQtyIndian(r.surplus_qty)}</td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.value)}</td>
                      <td className="py-2.5 px-2">{r.needy_depot ? depotName(r.needy_depot) : "-"}</td>
                      <td className="py-2.5 px-2 text-right">
                        <Link href="/proposals" className="text-action ts-small">
                          Open transfer
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">Non-moving and slow-moving</h2>
              <ExportCsvButton page="inventory" table="non_moving" filters={filters} sortParamPrefix="non_moving" />
            </div>
            {data.non_moving.rows.length === 0 ? (
              <p className="ts-small text-muted">No non-moving or slow-moving items match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Item" sortKey="description" paramPrefix="non_moving" />
                    <SortTh label="Depot" sortKey="depot_code" paramPrefix="non_moving" />
                    <SortTh label="Months since issue" align="right" sortKey="months_since_last_issue" paramPrefix="non_moving" />
                    <SortTh label="Value" align="right" sortKey="value" paramPrefix="non_moving" />
                    <SortTh label="Suggested action" sortKey="action" paramPrefix="non_moving" />
                  </tr>
                </thead>
                <tbody>
                  {data.non_moving.rows.map((r) => (
                    <tr key={`${r.pl_number}|${r.depot_code}`} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href={`/items/${encodeURIComponent(r.pl_number)}/${r.depot_code}`} className="hover:underline">
                          {r.description}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2">{depotName(r.depot_code)}</td>
                      <td className="py-2.5 px-2 text-right">{r.months_since_last_issue ?? "Never"}</td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.value)}</td>
                      <td className="py-2.5 px-2">{r.action}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <div className="flex items-center justify-end gap-2">
            {page > 1 ? (
              <Link className="btn-secondary" href={hrefForPage(filters, page - 1)}>
                Previous
              </Link>
            ) : null}
            {page * 10 < data.top_surplus.total || page * 10 < data.non_moving.total ? (
              <Link className="btn-secondary" href={hrefForPage(filters, page + 1)}>
                Next
              </Link>
            ) : null}
          </div>
        </>
      )}
    </div>
  );
}
