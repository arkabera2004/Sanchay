"use client";

import { useState, useTransition } from "react";
import { markForecastReviewed } from "@/lib/actions";

export function MarkReviewedButton({ pl, depot }: { pl: string; depot: string }) {
  const [done, setDone] = useState(false);
  const [pending, startTransition] = useTransition();

  if (done) return <span className="text-pass text-[12px] font-semibold">Marked as reviewed</span>;

  return (
    <button
      className="btn-secondary"
      disabled={pending}
      onClick={() => startTransition(async () => {
        await markForecastReviewed(pl, depot);
        setDone(true);
      })}
    >
      {pending ? "Marking..." : "Mark as reviewed"}
    </button>
  );
}
