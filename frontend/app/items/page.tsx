"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { Table, SortableTh, Td } from "@/components/ui/DataTable";
import { useSortableRows } from "@/lib/useSortableRows";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";
import { ItemRowLink } from "@/components/items/ItemRowLink";

export default function ItemsPage() {
  const [search, setSearch] = useState("");
  const { data: items, loading, error } = useApi(() => api.items(search ? { search } : {}), [search]);
  const { sorted, sortKey, sortDir, requestSort } = useSortableRows(items, (item, key) => {
    if (key === "pl_number") return item.pl_number;
    if (key === "category") return item.category;
    if (key === "criticality") return item.criticality;
    return item.description;
  });

  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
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
                <SortableTh sortKey="pl_number" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  PL number
                </SortableTh>
                <SortableTh sortKey="description" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Description
                </SortableTh>
                <SortableTh sortKey="category" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Category
                </SortableTh>
                <SortableTh sortKey="criticality" activeSortKey={sortKey} sortDir={sortDir} onSort={requestSort}>
                  Criticality
                </SortableTh>
              </tr>
            </thead>
            <tbody>
              {sorted.map((item) => (
                <tr key={item.id} className="hover:bg-action">
                  <Td className="text-primary font-display">
                    <ItemRowLink plNumber={item.pl_number} />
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
