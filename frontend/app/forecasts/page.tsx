"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { FilterChip } from "@/components/ui/FilterChip";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";

export default function ForecastsPage() {
  const [lowConfidenceOnly, setLowConfidenceOnly] = useState(false);
  const { data: forecasts, loading, error } = useApi(
    () => api.forecasts(lowConfidenceOnly ? { confidence: "low" } : {}),
    [lowConfidenceOnly],
  );

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Forecasts</h1>
        <IllustrativeDataBadge />
      </div>

      <div className="flex gap-2">
        <FilterChip label="All" active={!lowConfidenceOnly} onClick={() => setLowConfidenceOnly(false)} />
        <FilterChip label="Low confidence" active={lowConfidenceOnly} onClick={() => setLowConfidenceOnly(true)} />
      </div>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load forecasts" description={error} />
        ) : !forecasts || forecasts.length === 0 ? (
          <EmptyState icon="forecast" title="No forecasts" description="Run the weekly pipeline to generate forecasts." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>Item</Th>
                <Th>Depot</Th>
                <Th>Model</Th>
                <Th>Forecast (p50)</Th>
                <Th>Range</Th>
                <Th>Backtest error</Th>
                <Th>Confidence</Th>
              </tr>
            </thead>
            <tbody>
              {forecasts.map((f, idx) => (
                <tr key={idx} className="hover:bg-action">
                  <Td>
                    <Link href={`/items/${f.item.pl_number}/${f.depot.code}`} className="hover:underline">
                      {f.item.pl_number}
                    </Link>
                  </Td>
                  <Td>{f.depot.name}</Td>
                  <Td className="text-tertiary">{f.model}</Td>
                  <Td className="tabular-nums">{f.p50.toFixed(0)}</Td>
                  <Td className="tabular-nums text-tertiary">
                    {f.p10.toFixed(0)}–{f.p90.toFixed(0)}
                  </Td>
                  <Td className="tabular-nums text-tertiary">{f.backtest_error.toFixed(2)}</Td>
                  <Td>
                    <StatusBadge status={f.confidence === "low" ? "warning" : "success"}>{f.confidence}</StatusBadge>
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
