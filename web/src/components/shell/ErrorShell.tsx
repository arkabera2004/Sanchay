"use client";

import Link from "next/link";
import { Sidebar } from "./Sidebar";

/** Shared body for every route's error.tsx (Next's error boundaries are
 * always Client Components, so they can't call the async, server-only
 * AppShell) - renders inside the same sidebar layout instead of a bare
 * full-screen card, so a failed page never looks like the whole app
 * went down. `error.message` is shown only when it looks like
 * something a user could act on; a minified React digest (e.g.
 * "Minified React error #441") is replaced with a generic message -
 * never shown to a user. */
function readableMessage(error: Error): string {
  const message = error.message || "";
  if (!message || /minified react error/i.test(message) || /^error:?\s*\d+$/i.test(message.trim())) {
    return "Something went wrong loading this page. Try again, or check Data sources if this keeps happening.";
  }
  return message;
}

export function ErrorShell({ title, error, reset }: { title: string; error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <Sidebar asOf={null} viewerRole="stores_officer" />
      <main className="flex-1 overflow-y-auto px-8 py-7 flex items-center justify-center" tabIndex={0} aria-label="Main content">
        <div className="card p-6 max-w-md flex flex-col gap-3">
          <h1 className="font-semibold ts-section text-fail">{title} couldn&apos;t load</h1>
          <p className="ts-body text-body">{readableMessage(error)}</p>
          <div className="flex items-center gap-2">
            <button className="btn-primary" onClick={reset}>
              Retry
            </button>
            <Link href="/" className="btn-secondary">
              Home
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
