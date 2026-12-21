"use client";

import * as React from "react";
import type { FilterDefinition, FilterKey } from "../data";
import { AppIcon } from "../ui/app-icon";
import { FilterChip } from "../ui/filter-chip";
import { IconButton } from "../ui/icon-button";

export interface ActionQueueProps {
  totalCount: number;
  filters: FilterDefinition[];
  selectedFilter: FilterKey;
  onSelectFilter: (key: FilterKey) => void;
  searchQuery: string;
  onSearchChange: (value: string) => void;
  children: React.ReactNode;
}

export function ActionQueue({
  totalCount,
  filters,
  selectedFilter,
  onSelectFilter,
  searchQuery,
  onSearchChange,
  children,
}: ActionQueueProps) {
  const [searchOpen, setSearchOpen] = React.useState(false);
  const inputRef = React.useRef<HTMLInputElement>(null);

  React.useEffect(() => {
    if (searchOpen) {
      inputRef.current?.focus();
    }
  }, [searchOpen]);

  return (
    <section aria-label="Action Needed Queue" className="mt-5">
      {/* Header row */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-baseline gap-2">
          <h2 className="cc-type-heading-sm text-cc-primary">
            Action Needed Queue
          </h2>
          <span className="cc-type-body-sm tabular-nums text-cc-tertiary">
            ({totalCount})
          </span>
        </div>

        {/* Restrained search trigger / expandable input */}
        <div className="flex items-center gap-2">
          {searchOpen || searchQuery ? (
            <div className="flex h-8 items-center gap-1.5 rounded-full border border-cc-default bg-cc-raised px-2.5 transition-colors duration-150 focus-within:border-cc-active">
              <AppIcon name="search" size="sm" tone="tertiary" />
              <input
                ref={inputRef}
                type="search"
                value={searchQuery}
                onChange={(e) => onSearchChange(e.target.value)}
                placeholder="Filter asset, issue, driver..."
                aria-label="Search action queue"
                className="cc-type-caption w-[180px] bg-transparent text-cc-primary placeholder:text-cc-tertiary focus:outline-none sm:w-[210px]"
              />
              <button
                type="button"
                aria-label="Clear search"
                onClick={() => {
                  onSearchChange("");
                  setSearchOpen(false);
                }}
                className="inline-flex items-center justify-center text-cc-icon-tertiary transition-colors duration-150 hover:text-cc-icon-primary cursor-pointer"
              >
                <AppIcon name="close" size="xs" />
              </button>
            </div>
          ) : (
            <IconButton
              icon="search"
              label="Search action queue"
              size="sm"
              variant="subtle"
              iconSize="md"
              onClick={() => setSearchOpen(true)}
            />
          )}
        </div>
      </div>

      {/* Horizontal filter pills */}
      <div
        role="toolbar"
        aria-label="Filter action queue"
        className="cc-scroll mt-3 flex items-center gap-1.5 overflow-x-auto pb-1"
      >
        {filters.map((filter) => (
          <FilterChip
            key={filter.id}
            label={filter.label}
            count={filter.count}
            tone={filter.tone}
            selected={selectedFilter === filter.id}
            onClick={() => onSelectFilter(filter.id)}
          />
        ))}
      </div>

      {/* Table container */}
      <div className="mt-3 overflow-hidden rounded-[14px] border border-cc-muted bg-cc-container">
        {children}
      </div>
    </section>
  );
}
