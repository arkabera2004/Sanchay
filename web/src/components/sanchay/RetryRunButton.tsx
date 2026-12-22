"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { retryRun } from "@/lib/actions";

export function RetryRunButton({ runId, label }: { runId: string; label: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  return (
    <button
      className="btn-primary disabled:opacity-60"
      disabled={pending}
      onClick={async () => {
        setPending(true);
        try {
          await retryRun(runId, "weekly");
          router.refresh();
        } finally {
          setPending(false);
        }
      }}
    >
      {pending ? "Retrying..." : `Retry from ${label}`}
    </button>
  );
}
