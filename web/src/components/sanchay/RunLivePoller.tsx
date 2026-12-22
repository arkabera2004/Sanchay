"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

const POLL_MS = 2000;

/** Board 3 S6.19: poll GET /runs/{id} every 2s while a run is in
 * progress, stop on done/failed/paused - router.refresh() re-fetches
 * this server component's props from the same core endpoint. */
export function RunLivePoller({ status }: { status: string | null }) {
  const router = useRouter();

  useEffect(() => {
    if (status !== "running") return;
    const id = setInterval(() => router.refresh(), POLL_MS);
    return () => clearInterval(id);
  }, [status, router]);

  return null;
}
