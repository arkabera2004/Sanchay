"use client";

import { useState } from "react";
import { api, type SourceRow } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Drawer } from "@/components/ui/Drawer";
import { FilterChip } from "@/components/ui/FilterChip";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";

const KINDS = [
  { value: "issues", label: "Issues" },
  { value: "stock", label: "Stock" },
  { value: "po", label: "Purchase orders" },
  { value: "lead_time", label: "Lead time" },
] as const;

export function SourcesDrawer({ open, onClose, pl, depot }: { open: boolean; onClose: () => void; pl: string; depot: string }) {
  const [kind, setKind] = useState<(typeof KINDS)[number]["value"]>("issues");
  const { data: rows, loading, error } = useApi(() => (open ? api.sources(pl, kind, depot) : Promise.resolve([])), [open, pl, depot, kind]);

  return (
    <Drawer open={open} onClose={onClose} title={`Sources · ${pl}`}>
      <div className="flex gap-1 flex-wrap mb-4">
        {KINDS.map((k) => (
          <FilterChip key={k.value} label={k.label} active={kind === k.value} onClick={() => setKind(k.value)} />
        ))}
      </div>
      {loading ? (
        <Skeleton className="h-48 w-full" />
      ) : error ? (
        <EmptyState icon="info" title="Couldn't load sources" description={error} />
      ) : !rows || rows.length === 0 ? (
        <EmptyState icon="info" title="No raw records" description="Nothing seeded for this kind yet." />
      ) : (
        <Table>
          <thead>
            <tr>{columnsFor(kind).map((c) => <Th key={c}>{c}</Th>)}</tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                {cellsFor(kind, r).map((v, j) => (
                  <Td key={j} className="text-tertiary">
                    {v ?? "—"}
                  </Td>
                ))}
              </tr>
            ))}
          </tbody>
        </Table>
      )}
    </Drawer>
  );
}

function columnsFor(kind: string): string[] {
  if (kind === "issues") return ["Date", "Qty", "Source", "Flag"];
  if (kind === "stock") return ["Date", "On hand", "Source"];
  if (kind === "po") return ["PO no", "Vendor", "Qty", "Due", "Status"];
  return ["Vendor", "Ordered", "Received", "Lead time (days)"];
}

function cellsFor(kind: string, r: SourceRow): (string | number | null | undefined)[] {
  if (kind === "issues") return [r.date, r.qty, r.source_ref, r.flag];
  if (kind === "stock") return [r.date, r.on_hand, r.source_ref];
  if (kind === "po") return [r.po_no, r.vendor, r.qty, r.due_date, r.status];
  return [r.vendor, r.ordered, r.received, r.lead_time_days];
}
