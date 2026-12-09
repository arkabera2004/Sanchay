"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Table, Th, Td } from "@/components/ui/DataTable";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";

export default function ItemsPage() {
  const [search, setSearch] = useState("");
  const { data: items, loading, error } = useApi(() => api.items(search ? { search } : {}), [search]);
  const { data: depots } = useApi(() => api.depots());

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Items</h1>
        <IllustrativeDataBadge />
      </div>

      <div className="relative max-w-sm">
        <AppIcon name="search" size="sm" className="absolute left-3 top-1/2 -translate-y-1/2 text-icon-tertiary" />
        <input
          aria-label="Search items by PL number or description"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by PL number or description"
          className="w-full h-9 pl-9 pr-3 rounded-lg bg-action text-body-md text-primary placeholder:text-tertiary outline-none border border-transparent focus-visible:border-active"
        />
      </div>

      <Card>
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : error ? (
          <EmptyState icon="info" title="Couldn't load items" description={error} />
        ) : !items || items.length === 0 ? (
          <EmptyState icon="item" title="No items found" description="Try a different search term." />
        ) : (
          <Table>
            <thead>
              <tr>
                <Th>PL number</Th>
                <Th>Description</Th>
                <Th>Category</Th>
                <Th>Criticality</Th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-action">
                  <Td className="text-primary font-display">
                    <Link href={`/items/${item.pl_number}/${depots?.[0]?.code ?? ""}`} className="hover:underline">
                      {item.pl_number}
                    </Link>
                  </Td>
                  <Td>{item.description}</Td>
                  <Td className="text-tertiary">{item.category}</Td>
                  <Td className="text-tertiary capitalize">{item.criticality}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}
      </Card>
    </div>
  );
}
