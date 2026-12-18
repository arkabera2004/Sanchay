"use client";

import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Table, SortableTh, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";
import { RuleBasisChip } from "@/components/ui/RuleBasisChip";
import { useSortableRows } from "@/lib/useSortableRows";
import type { PolicyListRow } from "@/lib/api";

function Delta({ onRecord, proposed }: { onRecord: number | null; proposed: number }) {
  if (onRecord === null || onRecord === 0) return <span className="text-tertiary">—</span>;
  const pct = ((proposed - onRecord) / onRecord) * 100;
  const tone = pct > 0 ? "text-warning" : pct < 0 ? "text-success" : "text-tertiary";
  return (
    <span className={`inline-flex items-center gap-1 tabular-nums ${tone}`}>
      {pct !== 0 && <AppIcon name={pct > 0 ? "arrowUp" : "arrowDown"} size="xs" />}
      {pct > 0 ? "+" : ""}
      {pct.toFixed(0)}%
    </span>
  );
}

export default function PolicyPage() {
  const { data: policies, loading, error } = useApi(() => api.policies());
  const { sorted, sortKey, sortDir, requestSort } = useSortableRows(policies, (p: PolicyListRow, key) => {
    if (key === "item") return p.item.pl_number;
    if (key === "depot") return p.depot.name;
    if (key === "service_level") return p.service_level;
    if (key === "safety_stock") return p.safety_stock;
    if (key === "reorder_point") return p.reorder_point;
    if (key === "aac_on_record") return p.aac_on_record ?? -Infinity;
    return p.proposed_aac;
  });

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Policy</h1>
        <IllustrativeDataBadge />
      </div>
      <p className="text-body-md text-tertiary max-w-2xl">
        Today: AAC is the average of the last 3 years, buffer is a fixed share by category, review happens once a year.
        With Sanchay: AAC is forecast from issues, fleet and schedules; safety stock is sized to each item&apos;s own
        demand and lead-time swings; review happens every week.
      </p>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load policies" description={error} />
        ) : !policies || policies.length === 0 ? (
          <EmptyState icon="policy" title="No policies" description="Run the weekly pipeline to generate policies." />
        ) : (
          <Table>
            <thead>
              <tr>
                <SortableTh sortKey="item" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>Item</SortableTh>
                <SortableTh sortKey="depot" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>Depot</SortableTh>
                <SortableTh sortKey="service_level" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Service level
                </SortableTh>
                <SortableTh sortKey="safety_stock" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Safety stock
                </SortableTh>
                <SortableTh sortKey="reorder_point" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Reorder point
                </SortableTh>
                <SortableTh sortKey="aac_on_record" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  AAC on record
                </SortableTh>
                <SortableTh sortKey="proposed_aac" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  AAC proposed
                </SortableTh>
                <Th>Delta</Th>
                <Th>Basis</Th>
              </tr>
            </thead>
            <tbody>
              {sorted.map((p, idx) => (
                <tr key={idx} className="hover:bg-action">
                  <Td>
                    <Link href={`/items/${p.item.pl_number}/${p.depot.code}`} className="hover:underline">
                      {p.item.pl_number}
                    </Link>
                  </Td>
                  <Td>{p.depot.name}</Td>
                  <Td className="tabular-nums text-tertiary">{(p.service_level * 100).toFixed(0)}%</Td>
                  <Td className="tabular-nums text-tertiary">{p.safety_stock.toFixed(0)}</Td>
                  <Td className="tabular-nums text-tertiary">{p.reorder_point.toFixed(0)}</Td>
                  <Td className="tabular-nums text-tertiary">{p.aac_on_record?.toFixed(0) ?? "—"}</Td>
                  <Td className="tabular-nums text-primary">{p.proposed_aac.toFixed(0)}</Td>
                  <Td>
                    <Delta onRecord={p.aac_on_record} proposed={p.proposed_aac} />
                  </Td>
                  <Td>
                    <RuleBasisChip ruleIds={p.rule_ids} />
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}
      </Card>
    </div>
  );
}
