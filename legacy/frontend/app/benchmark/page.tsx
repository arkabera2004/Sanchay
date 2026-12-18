"use client";

import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { PanelHeader } from "@/components/ui/Panel";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";

export default function BenchmarkPage() {
  const { data: benchmark, loading, error } = useApi(() => api.benchmark());

  const meanMase = benchmark ? Object.entries(benchmark.mean_mase).sort((a, b) => a[1] - b[1]) : [];
  const winCounts = benchmark ? Object.entries(benchmark.win_counts).sort((a, b) => b[1] - a[1]) : [];

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Benchmark</h1>
        <IllustrativeDataBadge />
      </div>
      <p className="text-body-md text-tertiary max-w-2xl">
        R6&apos;s model-selection machinery run against 2,674 real intermittent monthly series from the Monash car
        parts dataset (car part sales, Jan 1998-Mar 2002) — a sanity check against real-world demand, not just the
        synthetic demo.
      </p>

      {loading ? (
        <Skeleton className="h-64 w-full" />
      ) : error || !benchmark ? (
        <EmptyState
          icon="benchmark"
          title="No benchmark run yet"
          description="Run `python -m sanchay benchmark carparts` to populate this page."
        />
      ) : (
        <div className="space-y-4">
          <p className="text-caption text-tertiary">Series scored: {benchmark.series_scored.toLocaleString()}</p>

          <Card>
            <PanelHeader title="Mean MASE per model" hint="Series where MASE is defined, lowest first" />
            <Table>
              <thead>
                <tr>
                  <Th>Model</Th>
                  <Th>Mean MASE</Th>
                </tr>
              </thead>
              <tbody>
                {meanMase.map(([model, value]) => (
                  <tr key={model}>
                    <Td className="text-primary">{model}</Td>
                    <Td className="tabular-nums text-secondary">{value.toFixed(4)}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </Card>

          <Card>
            <PanelHeader title="Win counts" hint="Lowest MASE, WAPE fallback — same rule as pick_winner" />
            <Table>
              <thead>
                <tr>
                  <Th>Model</Th>
                  <Th>Wins</Th>
                </tr>
              </thead>
              <tbody>
                {winCounts.map(([model, count]) => (
                  <tr key={model}>
                    <Td className="text-primary">{model}</Td>
                    <Td className="tabular-nums text-secondary">{count.toLocaleString()}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </Card>
        </div>
      )}
    </div>
  );
}
