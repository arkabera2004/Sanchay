"use client";

import { ErrorShell } from "@/components/shell/ErrorShell";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <ErrorShell title="Vendor performance" error={error} reset={reset} />;
}
