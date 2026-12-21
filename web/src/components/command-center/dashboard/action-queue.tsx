"use client";

import * as React from "react";
import { Search, X } from "../icons";
import type { FilterDefinition, FilterKey } from "../data";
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
          <h2 className="text-[15px] font-medium leading-[20px] tracking-[-0.01em] text-primary">
            Action Needed Queue
          </h2>
          <span className="tabular-nums text-[13px] font-normal text-muted">
            ({totalCount})
          </span>
        </div>

        {/* Restrained search trigger / expandable input */}
        <div className="flex items-center gap-2">
          {searchOpen || searchQuery ? (
            <div className="flex h-[30px] items-center gap-1.5 rounded-full border border-default bg-surface-secondary px-2.5 transition-colors duration-150 focus-within:border-stroke-focus">
              <Search
                className="h-3.5 w-3.5 shrink-0 text-icon-muted"
                strokeWidth={1.6}
                aria-hidden="true"
              />
              <input
                ref={inputRef}
                type="search"
                value={searchQuery}
                onChange={(e) => onSearchChange(e.target.value)}
                placeholder="Filter asset, issue, driver..."
                aria-label="Search action queue"
                className="w-[180px] bg-transparent text-[11.5px] text-primary placeholder:text-muted focus:outline-none sm:w-[210px]"
              />
              <button
                type="button"
                aria-label="Clear search"
                onClick={() => {
                  onSearchChange("");
                  setSearchOpen(false);
                }}
                className="text-icon-muted transition-colors duration-150 hover:text-icon-primary cursor-pointer"
              >
                <X className="h-3 w-3" strokeWidth={1.7} />
              </button>
            </div>
          ) : (
            <IconButton
              size="sm"
              variant="surface"
              aria-label="Search action queue"
              onClick={() => setSearchOpen(true)}
              className="h-[30px] w-[30px]"
            >
              <Search className="h-3.5 w-3.5" strokeWidth={1.6} />
            </IconButton>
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
      <div className="mt-3 overflow-hidden rounded-[14px] border border-subtle bg-surface-primary">
        {children}
      </div>
    </section>
  );
}
