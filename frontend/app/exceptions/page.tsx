"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { FilterChip } from "@/components/ui/FilterChip";
import { StatusBadge, type Status } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";

const PRIORITY_TO_STATUS: Record<string, Status> = { critical: "critical", warning: "warning", info: "info" };

export default function ExceptionsPage() {
  const [priority, setPriority] = useState<string | null>(null);
  const { data: exceptions, loading, error } = useApi(() => api.exceptions(priority ? { priority } : {}), [priority]);

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Exceptions</h1>
        <IllustrativeDataBadge />
      </div>

      <div className="flex gap-2">
        <FilterChip label="All" active={priority === null} count={exceptions?.length} onClick={() => setPriority(null)} />
        <FilterChip label="Critical" active={priority === "critical"} onClick={() => setPriority("critical")} />
        <FilterChip label="Warning" active={priority === "warning"} onClick={() => setPriority("warning")} />
        <FilterChip label="Info" active={priority === "info"} onClick={() => setPriority("info")} />
      </div>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load exceptions" description={error} />
        ) : !exceptions || exceptions.length === 0 ? (
          <EmptyState icon="exceptions" title="No exceptions" description="Nothing needs attention right now." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>Priority</Th>
                <Th>Item</Th>
                <Th>Depot</Th>
                <Th>Reason</Th>
                <Th>Days left</Th>
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {exceptions.map((e) => (
                <tr key={e.id} className="hover:bg-action">
                  <Td>
                    <StatusBadge status={PRIORITY_TO_STATUS[e.priority] ?? "neutral"}>{e.priority}</StatusBadge>
                  </Td>
                  <Td>
                    <Link href={`/items/${e.item.pl_number}/${e.depot.code}`} className="hover:underline">
                      {e.item.pl_number} — {e.item.description}
                    </Link>
                  </Td>
                  <Td>{e.depot.name}</Td>
                  <Td className="text-tertiary">{e.reason}</Td>
                  <Td className="tabular-nums">{e.days_left}</Td>
                  <Td className="text-tertiary capitalize">{e.status}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}
      </Card>
    </div>
  );
}
