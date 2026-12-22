"use client";

import * as React from "react";
import type { ActionQueueRow } from "../data";
import { StatusBadge } from "../ui/status-badge";

export interface ActionTableProps {
  rows: ActionQueueRow[];
  activeId: string;
  onSelectRow: (id: string) => void;
}

export function ActionTable({
  rows,
  activeId,
  onSelectRow,
}: ActionTableProps) {
  const [checkedIds, setCheckedIds] = React.useState<Set<string>>(() => new Set());

  const allChecked = rows.length > 0 && rows.every((r) => checkedIds.has(r.id));

  const toggleAll = () => {
    setCheckedIds((prev) => {
      if (rows.length > 0 && rows.every((r) => prev.has(r.id))) {
        return new Set();
      }
      return new Set(rows.map((r) => r.id));
    });
  };

  const toggleOne = (id: string) => {
    setCheckedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  return (
    <div className="cc-scroll max-h-[360px] overflow-auto">
      <table className="w-full min-w-[700px] border-collapse text-left">
        <thead className="sticky top-0 z-10 bg-cc-raised">
          <tr className="cc-type-caption border-b border-cc-muted font-medium uppercase tracking-[0.07em] text-cc-tertiary">
            <th scope="col" className="w-10 py-2.5 pl-4 pr-2">
              <input
                type="checkbox"
                checked={allChecked}
                onChange={toggleAll}
                aria-label="Select all incidents"
                className="h-3.5 w-3.5 appearance-none rounded-[4px] border border-cc-default bg-cc-raised-2 transition-colors duration-150 checked:border-cc-action-primary checked:bg-cc-action-primary cursor-pointer"
              />
            </th>
            <th scope="col" className="w-[104px] whitespace-nowrap px-3 py-2.5">
              Priority
            </th>
            <th scope="col" className="w-[116px] whitespace-nowrap px-3 py-2.5">
              Asset
            </th>
            <th scope="col" className="px-3 py-2.5">
              Description
            </th>
            <th scope="col" className="w-[88px] whitespace-nowrap px-3 py-2.5 text-right">
              Time
            </th>
            <th scope="col" className="w-[152px] whitespace-nowrap py-2.5 pl-3 pr-4">
              Driver
            </th>
          </tr>
        </thead>
        <tbody className="cc-type-body-sm divide-y divide-cc-muted">
          {rows.length === 0 ? (
            <tr>
              <td
                colSpan={6}
                className="px-4 py-8 text-center text-cc-tertiary"
              >
                No queue items match the selected filter.
              </td>
            </tr>
          ) : (
            rows.map((row) => {
              const isSelected = row.id === activeId;
              const isChecked = checkedIds.has(row.id);

              return (
                <tr
                  key={row.id}
                  onClick={() => onSelectRow(row.id)}
                  data-selected={isSelected ? "true" : "false"}
                  className={`group cursor-pointer transition-colors duration-150 ${
                    isSelected ? "bg-cc-raised-2" : "hover:bg-cc-raised"
                  }`}
                >
                  <td
                    className="py-2 pl-4 pr-2"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <input
                      type="checkbox"
                      checked={isChecked}
                      onChange={() => toggleOne(row.id)}
                      aria-label={`Select ${row.asset}`}
                      className="h-3.5 w-3.5 appearance-none rounded-[4px] border border-cc-default bg-cc-raised-2 transition-colors duration-150 checked:border-cc-action-primary checked:bg-cc-action-primary cursor-pointer"
                    />
                  </td>
                  <td className="whitespace-nowrap px-3 py-2">
                    <StatusBadge status={row.priority} compact />
                  </td>
                  <td className="cc-type-label-sm whitespace-nowrap px-3 py-2 tabular-nums text-cc-primary">
                    {row.asset}
                  </td>
                  <td className="max-w-[360px] truncate px-3 py-2 text-cc-secondary transition-colors duration-150 group-hover:text-cc-primary">
                    {row.description}
                  </td>
                  <td className="cc-type-caption whitespace-nowrap px-3 py-2 text-right tabular-nums text-cc-tertiary">
                    {row.time}
                  </td>
                  <td className="whitespace-nowrap py-2 pl-3 pr-4 text-cc-secondary">
                    <div className="flex items-center gap-2">
                      <span
                        aria-hidden="true"
                        className="cc-type-caption flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-cc-muted bg-cc-raised text-[9.5px] font-medium text-cc-tertiary"
                      >
                        {row.driver
                          .split(" ")
                          .map((p) => p[0])
                          .join("")}
                      </span>
                      <span className="truncate">{row.driver}</span>
                    </div>
                  </td>
                </tr>
              );
            })
          )}
        </tbody>
      </table>
    </div>
  );
}
