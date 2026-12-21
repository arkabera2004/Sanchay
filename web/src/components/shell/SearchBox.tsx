"use client";

import { useEffect, useRef } from "react";
import { useRouter } from "next/navigation";

export function SearchBox() {
  const router = useRouter();
  const ref = useRef<HTMLInputElement>(null);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key !== "/" || e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      e.preventDefault();
      ref.current?.focus();
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  return (
    <input
      ref={ref}
      placeholder="Search PL number or item (press /)"
      className="w-72 h-7 px-2 rounded-md border border-line text-[12px] focus:outline-none focus-visible:ring-2 focus-visible:ring-action/30"
      onKeyDown={(e) => {
        if (e.key === "Enter") {
          const q = (e.target as HTMLInputElement).value;
          if (q.trim()) router.push(`/items?q=${encodeURIComponent(q)}`);
        }
      }}
    />
  );
}
