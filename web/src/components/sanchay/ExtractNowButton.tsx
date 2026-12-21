"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { extractSourcesNow } from "@/lib/actions";

export function ExtractNowButton() {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  return (
    <button
      className="btn-primary"
      disabled={pending}
      onClick={async () => {
        setPending(true);
        await extractSourcesNow();
        router.refresh();
        setPending(false);
      }}
    >
      {pending ? "Extracting..." : "Run extract now"}
    </button>
  );
}
