"use client";

import { useState } from "react";
import { IssuesPerMonth } from "@/components/ui/charts/IssuesPerMonth";
import { FamiliesAtAGlance } from "@/components/ui/charts/FamiliesAtAGlance";

/** U1 - the trend chart and the "Families at a glance" table share one
 * selected family: a table row click moves the chart's Family select,
 * and vice versa. */
export function IssuesPerMonthSection({
  byFamilyMonth,
  familiesSummary,
}: {
  byFamilyMonth: { family: string; month: string; qty: number }[];
  familiesSummary: { family: string; issues_12mo: number; share_pct: number; change_pct: number; peak_month: string | null; sparkline: number[] }[];
}) {
  const [family, setFamily] = useState<string | null>(null);

  return (
    <div className="flex flex-col gap-4">
      <div className="card p-5">
        <h2 className="ts-section font-semibold mb-3">Issues per month</h2>
        <IssuesPerMonth byFamilyMonth={byFamilyMonth} valueFormat="qty" family={family} onFamilyChange={setFamily} />
      </div>
      <div className="card p-5">
        <h2 className="ts-section font-semibold mb-3">Families at a glance</h2>
        <FamiliesAtAGlance rows={familiesSummary} onRowClick={setFamily} />
      </div>
    </div>
  );
}
