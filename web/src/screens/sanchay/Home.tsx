import Link from "next/link";
import type { HomeOut, SnapshotOut } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";

function daysTone(days: number): "fail" | "amber" | undefined {
  if (days < 30) return "fail";
  if (days < 60) return "amber";
  return undefined;
}

export function Home({ data, snapshot }: { data: HomeOut; snapshot: SnapshotOut }) {
  const weekOf = data.week_of ? new Date(data.week_of).toLocaleDateString("en-GB", { day: "numeric", month: "long" }) : null;
  const staleSource = snapshot.sources.find((s) => s.stale);

  return (
    <div className="flex flex-col gap-6">
      {staleSource ? (
        <Banner tone="amber" title={`The ${staleSource.name} extract failed`}>
          Everything below is from the last successful extract. Figures may be out of date until it&apos;s retried.
        </Banner>
      ) : null}
      <div>
        <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Monday brief</h1>
        <p className="text-body mt-1">
          {weekOf ? `Week of ${weekOf}. ` : ""}
          {data.items_checked.toLocaleString("en-IN")} items across {data.depots_checked} depots were checked
          overnight. {data.decisions_needed} need a decision from you.
        </p>
      </div>

      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="Items at risk"
          value={String(data.items_at_risk)}
          subtext={data.under_30_days_count > 0 ? `${data.under_30_days_count} under 30 days` : undefined}
          tone={data.items_at_risk > 0 ? "fail" : "pass"}
        />
        <StatCard
          label="Median days of cover"
          value={data.median_days_of_cover.toFixed(0)}
          subtext={`Safety items: ${data.median_days_of_cover_safety.toFixed(0)}`}
        />
        <StatCard
          label="Proposals waiting"
          value={String(data.proposals_waiting)}
          subtext={`${data.proposals_waiting_demands} demands, ${data.proposals_waiting_transfers} transfers`}
        />
        <StatCard
          label="Forecast accuracy, 12 weeks"
          value={`${data.sanchay_accuracy_pct_12w.toFixed(0)}%`}
          subtext={`AAC method on the same items: ${data.aac_accuracy_pct_12w.toFixed(0)}%`}
        />
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <h2 className="text-[15px] font-semibold mb-3">Decide first</h2>
          <div className="flex flex-col divide-y divide-line">
            {data.decide_first.map((row) => (
              <Link
                key={row.proposal_id}
                href={`/proposals/${row.proposal_id}`}
                className="flex items-center gap-4 py-3 hover:bg-surface-2 -mx-2 px-2 rounded-md"
              >
                <div className="w-14 shrink-0">
                  <span className={`font-semibold ${daysTone(row.days_left) === "fail" ? "text-fail" : daysTone(row.days_left) === "amber" ? "text-amber" : "text-ink"}`}>
                    {row.days_left.toFixed(0)}
                  </span>
                  <span className="text-[11px] text-muted ml-1">days</span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="truncate">
                    {row.description} <span className="text-muted text-[12px]">PL {row.pl_number}</span>
                  </div>
                  <div className="flex gap-1 mt-1">
                    {row.tags.map((tag) => (
                      <Chip key={tag} tone={tag === "Safety item" ? "fail" : tag === "Transfer possible" ? "pass" : "neutral"}>
                        {tag}
                      </Chip>
                    ))}
                  </div>
                </div>
                <button className="btn-secondary shrink-0">Review</button>
              </Link>
            ))}
            {data.decide_first.length === 0 ? <p className="text-muted py-3">Nothing waiting on you right now.</p> : null}
          </div>
          {data.decide_first_more_count > 0 ? (
            <Link href="/exceptions" className="text-action text-[12px] mt-3 inline-block">
              {data.decide_first_more_count} more items below reorder point - open the exception queue
            </Link>
          ) : null}
        </div>

        <div className="card p-5">
          <h2 className="text-[15px] font-semibold mb-3">What changed this week</h2>
          <ul className="flex flex-col gap-2 text-[13px]">
            <li>
              <span className="font-semibold">{data.what_changed_this_week.aac_moved_count}</span> items where the
              proposed AAC moved more than 10%
            </li>
            <li>
              <span className="font-semibold">{data.what_changed_this_week.lead_time_grew_vendor_count}</span> vendors
              whose real lead time grew
            </li>
            <li>
              <span className="font-semibold">{data.what_changed_this_week.donor_depot_count}</span> depots holding
              surplus that can cover a shortage elsewhere
            </li>
            <li>
              <span className="font-semibold">{data.what_changed_this_week.low_confidence_count}</span> forecasts
              marked low confidence
            </li>
          </ul>

          <h3 className="text-[12px] font-semibold uppercase tracking-[0.04em] text-muted mt-5 mb-2">
            Items below reorder point, by depot
          </h3>
          <div className="flex flex-col gap-1">
            {data.exceptions_by_depot.slice(0, 5).map((d) => (
              <div key={d.depot_code} className="flex items-center justify-between text-[13px]">
                <span>{d.depot_code}</span>
                <span className="text-muted">{d.count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
