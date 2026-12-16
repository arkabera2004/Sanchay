import type { ReactNode } from "react";
import { IconButton } from "./IconButton";

export interface DrawerProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
}

export function Drawer({ open, onClose, title, children }: DrawerProps) {
  return (
    <div
      className={`fixed inset-0 z-50 ${open ? "" : "pointer-events-none"}`}
      aria-hidden={!open}
      inert={!open || undefined}
    >
      <div
        onClick={onClose}
        className={`absolute inset-0 bg-black/60 transition-opacity duration-200 ${
          open ? "opacity-100" : "opacity-0"
        }`}
      />
      <div
        className={`absolute right-0 top-0 h-full w-full max-w-sm bg-container border-l border-default transition-transform duration-200 ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between p-4 border-b border-muted">
          {title && <h2 className="text-heading-md text-primary">{title}</h2>}
          <IconButton icon="close" label="Close" variant="ghost" onClick={onClose} />
        </div>
        <div className="p-4 overflow-y-auto h-[calc(100%-57px)]">{children}</div>
      </div>
    </div>
  );
}
