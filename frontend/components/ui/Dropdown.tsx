"use client";

import { useState } from "react";
import { AppIcon } from "./AppIcon";

export interface DropdownOption {
  value: string;
  label: string;
}

export interface DropdownProps {
  options: DropdownOption[];
  value: string;
  onChange: (value: string) => void;
  label?: string;
}

export function Dropdown({ options, value, onChange, label }: DropdownProps) {
  const [open, setOpen] = useState(false);
  const selected = options.find((o) => o.value === value);

  return (
    <div
      className="relative inline-block"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false);
      }}
    >
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2 h-8 px-3 rounded-lg bg-action text-label-sm text-secondary hover:bg-raised"
      >
        {label && selected && <span className="sr-only">{label}: </span>}
        {selected?.label ?? label ?? "Select"}
        <AppIcon name="chevronDown" size="xs" />
      </button>
      {open && (
        <ul
          role="listbox"
          className="absolute left-0 mt-1 min-w-[160px] rounded-lg border border-muted bg-raised py-1 shadow-xl z-20"
        >
          {options.map((option) => (
            <li key={option.value}>
              <button
                type="button"
                role="option"
                aria-selected={option.value === value}
                onClick={() => {
                  onChange(option.value);
                  setOpen(false);
                }}
                className={`block w-full text-left px-3 py-1.5 text-body-md ${
                  option.value === value ? "text-primary bg-action" : "text-secondary hover:bg-action"
                }`}
              >
                {option.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
