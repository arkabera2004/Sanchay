"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { startRun } from "@/lib/actions";

export function RunNowButton() {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  return (
    <button
      className="btn-primary disabled:opacity-60"
      disabled={pending}
      onClick={async () => {
        setPending(true);
        router.push("/run");
        try {
          await startRun("weekly");
          router.refresh();
        } finally {
          setPending(false);
        }
      }}
    >
      {pending ? "Running (several minutes)..." : "Run now"}
    </button>
  );
}
