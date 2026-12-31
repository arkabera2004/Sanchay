"use client";

import { ErrorShell } from "@/components/shell/ErrorShell";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <ErrorShell title="Consumption trends" error={error} reset={reset} />;
}
