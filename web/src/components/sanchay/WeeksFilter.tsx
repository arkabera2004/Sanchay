"use client";

import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { Select } from "@/components/ui/Select";

const OPTIONS = [
  { value: "4", label: "Last 4 weeks" },
  { value: "12", label: "Last 12 weeks" },
  { value: "26", label: "Last 26 weeks" },
];

export function WeeksFilter({ weeks }: { weeks: number }) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  function updateWeeks(value: string) {
    const params = new URLSearchParams(searchParams.toString());
    params.set("weeks", value);
    router.push(`${pathname}?${params.toString()}`);
  }

  return <Select value={String(weeks)} onChange={updateWeeks} options={OPTIONS} placeholder="Last 12 weeks" />;
}
