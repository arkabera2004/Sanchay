"use client";

import { ErrorShell } from "@/components/shell/ErrorShell";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <ErrorShell title="ABC-VED analysis" error={error} reset={reset} />;
}
