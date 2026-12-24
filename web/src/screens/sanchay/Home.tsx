import Link from "next/link";
import { depotName } from "@/lib/format";
import type { HomeOut, SnapshotOut } from "@/lib/api";
import { StatCard } from "@/components/ui/StatCard";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { AppIcon } from "@/components/ui/icons";
import { ExtractNowButton } from "@/components/sanchay/ExtractNowButton";

const SETUP_STEPS = [
  {
    n: 1,
    title: "Connect sources",
    badge: "Start here",
    body: "iMMS for stock, AAC and issues. UDM for issues at the depot counter. IREPS for orders and delivery dates.",
    status: "0 of 3 connected",
  },
  {
    n: 2,
    title: "Pick items and depots",
    body: "Start with one item family at a few depots. More can be added any week.",
    status: "Needs step 1",
  },
  {
    n: 3,
    title: "Run the first forecast",
    body: "About an hour for three years of history. The brief is ready when it ends.",
    status: "Needs step 2",
  },
];

function FirstUse() {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="ts-title">Set up Sanchay</h1>
        <p className="text-body mt-1">Nothing is connected yet. Three steps bring in the first forecast.</p>
      </div>

      <div className="card p-5 flex items-center gap-5">
        <span className="w-16 h-16 shrink-0 rounded-xl bg-action-bg flex items-center justify-center">
          <AppIcon name="source-imms" className="w-7 h-7 text-action" />
        </span>
        <div className="flex-1">
          <h2 className="ts-section font-semibold">Connect the stores systems to begin</h2>
          <p className="text-body mt-1">
            Sanchay reads nightly extracts from iMMS, UDM and IREPS. It never touches the live tables and writes
            nothing back in phase 1.
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <Link href="/sources" className="btn-primary">
            Connect a source
          </Link>
          <Link href="/sources" className="btn-secondary">
            Read the setup note
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {SETUP_STEPS.map((step) => (
          <div key={step.n} className={`card p-4 flex flex-col gap-2 ${step.n === 1 ? "border-action" : ""}`}>
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-2 font-semibold">
                <span className="w-5 h-5 rounded-full bg-action text-white flex items-center justify-center ts-small">
                  {step.n}
                </span>
                {step.title}
              </span>
              {step.badge ? <Chip tone="amber">{step.badge}</Chip> : null}
            </div>
            <p className="text-body ts-small">{step.body}</p>
            <span className="ts-small text-muted">{step.status}</span>
          </div>
        ))}
      </div>

      <div className="card p-4">
        <span className="font-semibold">What is needed from CRIS</span>{" "}
        <span className="text-body">A read only view or a nightly file for each system, and three years of issue history for the items chosen.</span>
      </div>
    </div>
  );
}

function daysTone(days: number): "fail" | "amber" | undefined {
  if (days < 30) return "fail";
  if (days < 60) return "amber";
  return undefined;
}

const TAG_PRIORITY = ["Safety item", "Transfer possible", "Waiting on order", "Low confidence"];
function primaryTag(tags: string[]): string | undefined {
  return TAG_PRIORITY.find((t) => tags.includes(t)) ?? tags[0];
}

export function Home({ data, snapshot }: { data: HomeOut; snapshot: SnapshotOut }) {
  if (data.items_checked === 0 && data.depots_checked === 0) return <FirstUse />;

  const weekOf = data.week_of ? new Date(data.week_of).toLocaleDateString("en-GB", { day: "numeric", month: "long" }) : null;
  const staleSource = snapshot.sources.find((s) => s.stale);
  const asOf = staleSource && snapshot.as_of ? `as of ${new Date(snapshot.as_of).toLocaleDateString("en-GB", { weekday: "long" })}` : null;
  const withAsOf = (subtext: string | undefined) => (asOf ? [subtext, asOf].filter(Boolean).join(" · ") : subtext);

  return (
    <div className="flex flex-col gap-6">
      {staleSource ? (
        <Banner
          tone="amber"
          title={`The ${staleSource.name} extract failed`}
          actions={
            <>
              <ExtractNowButton />
              <Link href="/sources" className="text-action ts-body font-medium flex items-center px-2">
                See details
              </Link>
            </>
          }
        >
          Everything below is from the last successful extract. Figures may be out of date until it&apos;s retried.
        </Banner>
      ) : null}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="ts-title">Monday brief</h1>
          <p className="text-body mt-1">
            {weekOf ? `Week of ${weekOf}. ` : ""}
            {data.items_checked.toLocaleString("en-IN")} items across {data.depots_checked} depots were checked
            overnight. {data.decisions_needed} need a decision from you.
          </p>
        </div>
        <div className="flex gap-2 shrink-0 pt-1">
          <Chip tone="amber">{data.items_at_risk.toLocaleString("en-IN")} below reorder point</Chip>
          {data.under_30_days_count > 0 ? <Chip tone="fail">{data.under_30_days_count} under 30 days</Chip> : null}
          {data.run_finished_at ? <Chip tone="pass">Run finished {data.run_finished_at.slice(11, 16)}</Chip> : null}
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="Items at risk"
          value={String(data.items_at_risk)}
          subtext={withAsOf(data.under_30_days_count > 0 ? `${data.under_30_days_count} under 30 days` : undefined)}
          tone={data.items_at_risk > 0 ? "fail" : "pass"}
        />
        <StatCard
          label="Median days of cover"
          value={data.median_days_of_cover.toFixed(0)}
          subtext={withAsOf(`Safety items: ${data.median_days_of_cover_safety.toFixed(0)}`)}
        />
        <StatCard
          label="Proposals waiting"
          value={String(data.proposals_waiting)}
          subtext={withAsOf(`${data.proposals_waiting_demands} demands, ${data.proposals_waiting_transfers} transfers`)}
        />
        <StatCard
          label="Forecast accuracy, 12 weeks"
          value={`${data.sanchay_accuracy_pct_12w.toFixed(0)}%`}
          subtext={withAsOf(`AAC method on the same items: ${data.aac_accuracy_pct_12w.toFixed(0)}%`)}
        />
      </div>

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-1.5 h-1.5 rounded-full inline-block bg-fail" />
            <h2 className="ts-section font-semibold">Decide first</h2>
            <span className="ts-small text-muted">ranked by days left and criticality</span>
          </div>
          <div className="flex flex-col divide-y divide-line">
            {data.decide_first.map((row, i) => {
              const tag = primaryTag(row.tags);
              return (
                <Link
                  key={row.proposal_id}
                  href={`/proposals/${row.proposal_id}`}
                  className={`flex items-center gap-4 py-3 -mx-2 px-2 rounded-md ${i === 0 ? "bg-amber-bg/40" : "hover:bg-surface-2"}`}
                >
                  <div className="w-14 shrink-0 flex flex-col items-start">
                    <span className={`font-semibold ts-section ${daysTone(row.days_left) === "fail" ? "text-fail" : daysTone(row.days_left) === "amber" ? "text-amber" : "text-ink"}`}>
                      {row.days_left.toFixed(0)}
                    </span>
                    <span className="ts-table-header text-muted">days</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="truncate font-medium">
                      {row.description} <span className="text-muted ts-small font-normal">PL {row.pl_number}</span>
                    </div>
                    {tag ? (
                      <div className="mt-1">
                        <Chip tone={tag === "Safety item" ? "fail" : tag === "Transfer possible" ? "pass" : tag === "Waiting on order" ? "violet" : "neutral"}>
                          {tag}
                        </Chip>
                      </div>
                    ) : null}
                  </div>
                  <button className={`shrink-0 ${i === 0 ? "btn-primary" : "btn-secondary"}`}>
                    {i === 0 ? "Review proposal" : "Review"}
                  </button>
                </Link>
              );
            })}
            {data.decide_first.length === 0 ? <p className="text-muted py-3">Nothing waiting on you right now.</p> : null}
          </div>
          {data.decide_first_more_count > 0 ? (
            <div className="flex items-center justify-between mt-3">
              <span className="text-muted ts-small">{data.decide_first_more_count} more items below reorder point</span>
              <Link href="/exceptions" className="text-action ts-small font-medium">
                Open the exception queue
              </Link>
            </div>
          ) : null}
        </div>

        <div className="card p-5">
          <h2 className="ts-section font-semibold mb-3">What changed this week</h2>
          <ul className="flex flex-col gap-2 ts-body">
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

          <div className="flex items-center justify-between mt-5 mb-2">
            <h3 className="ts-table-header font-semibold uppercase text-muted">
              Items below reorder point, by depot
            </h3>
            <span className="ts-table-header text-muted">of items held</span>
          </div>
          <div className="flex flex-col gap-2">
            {(() => {
              const top = data.exceptions_by_depot.slice(0, 3);
              const rest = data.exceptions_by_depot.slice(3);
              const restCount = rest.reduce((sum, d) => sum + d.count, 0);
              const restHeld = rest.reduce((sum, d) => sum + d.items_held, 0);
              const rows = rest.length > 0 ? [...top, { depot_code: null, count: restCount, items_held: restHeld, label: `${rest.length} others` }] : top;
              const maxRatio = Math.max(...rows.map((d) => (d.items_held > 0 ? d.count / d.items_held : 0)), 0.01);
              return rows.map((d, i) => {
                const ratio = d.items_held > 0 ? d.count / d.items_held : 0;
                const tone = i === 0 ? "bg-fail" : i < rows.length - 1 ? "bg-amber" : "bg-ink";
                return (
                  <div key={d.depot_code ?? "others"} className="flex items-center gap-2 ts-body">
                    <span className="w-28 shrink-0 truncate">{"label" in d ? d.label : depotName(d.depot_code)}</span>
                    <div className="flex-1 h-1.5 rounded-full bg-surface-2 overflow-hidden">
                      <div className={`h-full rounded-full ${tone}`} style={{ width: `${Math.min(100, (ratio / maxRatio) * 100)}%` }} />
                    </div>
                    <span className="text-muted w-6 text-right">{d.count}</span>
                  </div>
                );
              });
            })()}
          </div>
        </div>
      </div>
    </div>
  );
}
