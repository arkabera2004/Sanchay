"use client";

import { useState } from "react";
import { testSourceConnection } from "@/lib/actions";

export function TestConnectionButton({ sourceKey }: { sourceKey: string }) {
  const [result, setResult] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  return (
    <div className="flex flex-col gap-1">
      <button
        className="btn-secondary w-full"
        disabled={pending}
        onClick={async () => {
          setPending(true);
          const res = await testSourceConnection(sourceKey);
          setResult(res.ok ? `OK - ${res.detail}` : `Failed - ${res.detail}`);
          setPending(false);
        }}
      >
        {pending ? "Testing..." : "Test connection"}
      </button>
      {result ? <span className={`ts-table-header ${result.startsWith("OK") ? "text-pass" : "text-fail"}`}>{result}</span> : null}
    </div>
  );
}
