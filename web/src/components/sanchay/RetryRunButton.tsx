"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { retryRun } from "@/lib/actions";

export function RetryRunButton({ runId, label }: { runId: string; label: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  return (
    <div className="flex flex-col gap-1">
      <button
        className="btn-primary disabled:opacity-60"
        disabled={pending}
        onClick={async () => {
          setPending(true);
          setError(null);
          try {
            await retryRun(runId, "weekly");
            router.refresh();
          } catch {
            setError("Retry failed - please try again");
          } finally {
            setPending(false);
          }
        }}
      >
        {pending ? "Retrying..." : `Retry from ${label}`}
      </button>
      {error ? <p className="ts-small text-fail">{error}</p> : null}
    </div>
  );
}
