import type { TdHTMLAttributes, ThHTMLAttributes } from "react";
import { AppIcon } from "./AppIcon";
import type { SortDirection } from "@/lib/useSortableRows";

export function Table({ children }: { children: React.ReactNode }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-body-md">{children}</table>
    </div>
  );
}

export function Th({ className, ...rest }: ThHTMLAttributes<HTMLTableCellElement>) {
  return (
    <th
      className={`text-left text-label-sm text-tertiary font-medium border-b border-muted px-3 py-2 ${className ?? ""}`}
      {...rest}
    />
  );
}

export interface SortableThProps extends ThHTMLAttributes<HTMLTableCellElement> {
  sortKey: string;
  activeSortKey: string | null;
  sortDir: SortDirection;
  onSort: (key: string) => void;
}

export function SortableTh({ sortKey, activeSortKey, sortDir, onSort, children, className, ...rest }: SortableThProps) {
  const active = sortKey === activeSortKey;
  return (
    <th
      className={`text-left text-label-sm text-tertiary font-medium border-b border-muted px-3 py-2 ${className ?? ""}`}
      {...rest}
    >
      <button type="button" onClick={() => onSort(sortKey)} className="inline-flex items-center gap-1 hover:text-secondary">
        {children}
        <AppIcon name={active ? (sortDir === "asc" ? "arrowUp" : "arrowDown") : "sort"} size="xs" />
      </button>
    </th>
  );
}

export function Td({ className, ...rest }: TdHTMLAttributes<HTMLTableCellElement>) {
  return (
    <td
      className={`text-secondary border-b border-muted px-3 py-2 ${className ?? ""}`}
      {...rest}
    />
  );
}
