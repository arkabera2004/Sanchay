"use client";

import { useEffect, useRef } from "react";
import { useRouter } from "next/navigation";

// Board 2: "Keyboard: slash focuses search, J and K move through table
// rows, Enter opens the row." Highlights via a data attribute on each
// <tr data-row-href="..."> inside containerRef, rather than re-rendering
// the (server-rendered) table rows from here.
export function TableKeyNav({ containerId }: { containerId: string }) {
  const router = useRouter();
  const indexRef = useRef(-1);

  useEffect(() => {
    function rows() {
      const container = document.getElementById(containerId);
      return container ? Array.from(container.querySelectorAll<HTMLElement>("tr[data-row-href]")) : [];
    }

    function highlight(list: HTMLElement[]) {
      list.forEach((r, i) => r.classList.toggle("bg-surface-2", i === indexRef.current));
      const el = list[indexRef.current];
      if (el) el.scrollIntoView({ block: "nearest" });
    }

    function onKeyDown(e: KeyboardEvent) {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      const list = rows();
      if (list.length === 0) return;

      if (e.key === "j") {
        e.preventDefault();
        indexRef.current = Math.min(indexRef.current + 1, list.length - 1);
        highlight(list);
      } else if (e.key === "k") {
        e.preventDefault();
        indexRef.current = Math.max(indexRef.current - 1, 0);
        highlight(list);
      } else if (e.key === "Enter" && indexRef.current >= 0) {
        const href = list[indexRef.current]?.dataset.rowHref;
        if (href) router.push(href);
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [containerId, router]);

  return null;
}
