import Link from "next/link";
import { depotName, formatMoneyIndian } from "@/lib/format";
import type { ImpactOut, AnalyticsFilters } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { AnalyticsFilterBar } from "@/components/sanchay/AnalyticsFilterBar";
import { ExportCsvButton } from "@/components/sanchay/ExportCsvButton";
import { StackedBar } from "@/components/ui/charts/StackedBar";
import { CompactDecisionsSummary } from "@/components/ui/charts/CompactDecisionsSummary";
import { SortTh } from "@/components/ui/SortableTable";
import { Pagination } from "@/components/ui/Pagination";

/** U4 - a weekly stacked bar with 0-2 total decisions reads as a
 * broken, mostly-empty chart, not "nothing much has happened yet". */
const FEW_DECISIONS_CUTOFF = 3;

const STATUS_COLORS: Record<string, string> = {
  approved: "var(--color-pass)",
  changed: "var(--color-amber)",
  rejected: "var(--color-fail)",
};

function hrefForPage(filters: AnalyticsFilters, page: number): string {
  const params = new URLSearchParams();
  if (filters.depot) params.set("depot", filters.depot);
  if (filters.family) params.set("family", filters.family);
  if (filters.criticality) params.set("criticality", filters.criticality);
  if (filters.months) params.set("months", filters.months);
  if (filters.q) params.set("q", filters.q);
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.dir) params.set("dir", filters.dir);
  if (filters.pattern_sort) params.set("pattern_sort", filters.pattern_sort);
  if (filters.pattern_dir) params.set("pattern_dir", filters.pattern_dir);
  params.set("page", String(page));
  return `/analytics/impact?${params.toString()}`;
}

export function DecisionsAndImpact({
  data,
  filters,
  page,
  pageSize,
}: {
  data: ImpactOut;
  filters: AnalyticsFilters;
  page: number;
  pageSize: number;
}) {
  const fewDecisions = data.decided_count < FEW_DECISIONS_CUTOFF;
  const weekTotals = data.by_week.reduce(
    (sum, w) => ({ approved: sum.approved + w.approved, changed: sum.changed + w.changed, rejected: sum.rejected + w.rejected }),
    { approved: 0, changed: 0, rejected: 0 },
  );

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Decisions and impact</h1>
          <p className="text-body mt-1">What officers decided, how fast, and what Sanchay changed vs the AAC method.</p>
        </div>
        <ExportCsvButton page="impact" table="by_depot" filters={filters} />
      </div>

      <AnalyticsFilterBar />

      <>
          <div className="grid grid-cols-4 gap-4">
            <StatCard label="Decided" value={String(data.decided_count)} />
            <StatCard label="Approval rate" value={`${(data.approval_rate * 100).toFixed(0)}%`} />
            <StatCard label="Median time to decide" value={data.median_decide_hours != null ? `${data.median_decide_hours.toFixed(0)}h` : "-"} />
            <StatCard
              label="Moved out of under-30-days (approx.)"
              value={String(data.moved_out_of_30d_count)}
              subtext="Compares exception status today vs at proposal creation, not a true history"
            />
          </div>

          <div className="grid grid-cols-[2fr_1fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Approved, changed, rejected per week</h2>
              {fewDecisions ? (
                <CompactDecisionsSummary approved={weekTotals.approved} changed={weekTotals.changed} rejected={weekTotals.rejected} />
              ) : (
                <StackedBar
                  title="Approved, changed, rejected per week"
                  data={data.by_week.map((w) => ({ label: w.week, segments: { approved: w.approved, changed: w.changed, rejected: w.rejected } }))}
                  segmentKeys={["approved", "changed", "rejected"]}
                  segmentColors={STATUS_COLORS}
                  valueFormat="plain"
                />
              )}
            </div>
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Reject reasons</h2>
              {data.reject_reasons.length === 0 ? (
                <p className="ts-small text-muted">No rejections in this period.</p>
              ) : (
                <table className="w-full ts-small">
                  <tbody>
                    {data.reject_reasons.map((r) => (
                      <tr key={r.reason} className="border-t border-line first:border-t-0">
                        <td className="py-1.5 pr-2 text-muted">{r.reason}</td>
                        <td className="py-1.5 text-right font-semibold">{r.count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

          <div className="grid grid-cols-[2fr_1fr] gap-4">
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">Sanchay vs AAC accuracy, by pattern</h2>
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Pattern" sortKey="pattern" paramPrefix="pattern" />
                    <SortTh label="Sanchay accuracy" align="right" sortKey="sanchay_accuracy_pct" paramPrefix="pattern" />
                    <SortTh label="AAC method" align="right" sortKey="aac_accuracy_pct" paramPrefix="pattern" />
                    <th className="py-2 px-2 font-semibold text-right">Difference</th>
                  </tr>
                </thead>
                <tbody>
                  {data.accuracy_by_pattern.map((p) => {
                    const diff = Math.round(p.sanchay_accuracy_pct - p.aac_accuracy_pct);
                    return (
                      <tr key={p.pattern} className="border-t border-line">
                        <td className="py-2.5 px-2">{p.pattern}</td>
                        <td className="py-2.5 px-2 text-right">{p.sanchay_accuracy_pct.toFixed(0)}%</td>
                        <td className="py-2.5 px-2 text-right">{p.aac_accuracy_pct.toFixed(0)}%</td>
                        <td className={`py-2.5 px-2 text-right ${diff > 0 ? "text-pass" : diff < 0 ? "text-fail" : "text-muted"}`}>
                          {diff === 0 ? "+0" : `${diff > 0 ? "+" : "-"}${Math.abs(diff)}`}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <div className="card p-5 flex flex-col gap-3">
              <h2 className="ts-section font-semibold">AAC change value</h2>
              <StatCard label="Sanchay says buy more" value={formatMoneyIndian(data.aac_change_value.buy_more)} tone="neutral" />
              <StatCard label="Sanchay frees money" value={formatMoneyIndian(Math.abs(data.aac_change_value.buy_less))} tone="pass" />
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="ts-section font-semibold">By depot</h2>
              <ExportCsvButton page="impact" table="by_depot" filters={filters} />
            </div>
            {data.by_depot.rows.length === 0 ? (
              <p className="ts-small text-muted">No decisions match these filters.</p>
            ) : (
              <table className="w-full ts-body">
                <thead>
                  <tr className="ts-table-header text-muted text-left">
                    <SortTh label="Depot" sortKey="depot_code" />
                    <SortTh label="Proposals" align="right" sortKey="proposals" />
                    <SortTh label="Approval %" align="right" sortKey="approval_pct" />
                    <SortTh label="Median time" align="right" sortKey="median_decide_hours" />
                    <SortTh label="Value approved" align="right" sortKey="value_approved" />
                  </tr>
                </thead>
                <tbody>
                  {data.by_depot.rows.map((r) => (
                    <tr key={r.depot_code} className="border-t border-line hover:bg-surface-2">
                      <td className="py-2.5 px-2">
                        <Link href="/depots" className="hover:underline">
                          {depotName(r.depot_code)}
                        </Link>
                      </td>
                      <td className="py-2.5 px-2 text-right">{r.proposals}</td>
                      <td className="py-2.5 px-2 text-right">{(r.approval_pct * 100).toFixed(0)}%</td>
                      <td className="py-2.5 px-2 text-right">{r.median_decide_hours != null ? `${r.median_decide_hours.toFixed(0)}h` : "-"}</td>
                      <td className="py-2.5 px-2 text-right">{formatMoneyIndian(r.value_approved)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <Pagination total={data.by_depot.total} page={page} pageSize={pageSize} hrefForPage={(p) => hrefForPage(filters, p)} />
        </>
    </div>
  );
}
