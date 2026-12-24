import Link from "next/link";
import { depotName, formatShortDate, formatQtyIndian } from "@/lib/format";
import { formatDecisionTime } from "@/lib/time";
import type { ItemDetailOut, AuditEntry } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { SegmentedTabs } from "@/components/ui/SegmentedTabs";
import { ForecastChart } from "@/components/sanchay/ForecastChart";
import { BodhamPanel } from "@/components/sanchay/BodhamPanel";
import { MarkReviewedButton } from "@/components/sanchay/MarkReviewedButton";

const SOURCES_FOR_ITEM = [
  { system: "iMMS", label: "On-hand quantity and bin stock" },
  { system: "UDM", label: "Monthly issue history behind the forecast" },
  { system: "IREPS", label: "Open order quantity, vendor and promised date" },
  { system: "Purti", label: "Vendor lead time and its spread" },
];

const DRIVER_LABELS: Record<string, string> = {
  season: "Season",
  fleet: "Fleet holdings",
  overhaul: "Overhaul schedule",
};

export function ItemDetail({ data, history, tab }: { data: ItemDetailOut; history: AuditEntry[]; tab: string }) {
  const confidenceTone = data.confidence_band === "High" ? "pass" : data.confidence_band === "Medium" ? "amber" : "fail";
  const itemHref = (t: string) => `/items/${encodeURIComponent(data.pl_number)}/${encodeURIComponent(data.depot_code)}?tab=${t}`;

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center justify-between">
        <div>
          <Link href="/items" className="ts-small text-muted hover:underline">
            Items
          </Link>
          <h1 className="ts-title">{data.description}</h1>
          <div className="flex items-center gap-2 mt-1 ts-body text-muted">
            <span>
              PL {data.pl_number} · {depotName(data.depot_code)}
            </span>
            <Chip>{data.criticality.charAt(0).toUpperCase() + data.criticality.slice(1)}</Chip>
            <Chip>{data.pattern}</Chip>
            <Chip tone={confidenceTone}>{data.confidence_band} confidence</Chip>
          </div>
        </div>
        <div className="flex gap-2">
          <BodhamPanel pl={data.pl_number} depot={data.depot_code} itemDescription={data.description} />
          {tab === "forecast" && data.confidence_band === "Low" ? (
            <MarkReviewedButton pl={data.pl_number} depot={data.depot_code} />
          ) : null}
        </div>
      </div>

      <SegmentedTabs
        tabs={[
          { key: "forecast", label: "Forecast" },
          { key: "stock_policy", label: "Stock policy" },
          { key: "history", label: "History" },
          { key: "sources", label: "Sources" },
        ]}
        active={tab}
        hrefFor={itemHref}
      />

      {tab === "forecast" && data.confidence_band === "Low" ? (
        <Banner
          tone="amber"
          title={`Low confidence: this forecast was right only ${data.backtest_accuracy_pct.toFixed(0)}% of the time in the backtest`}
        >
          Treat the number as a guide and check by hand.
        </Banner>
      ) : null}

      {tab === "forecast" && data.similar_item ? (
        <Banner tone="violet" title="No issue history yet - the forecast is borrowed from a similar item">
          {data.similar_item.reason}
        </Banner>
      ) : null}

      {tab === "stock_policy" ? (
        <div className="card p-5 max-w-md">
          <h2 className="ts-section font-semibold mb-3">Stock policy</h2>
          <dl className="flex flex-col gap-2 ts-body">
            <div className="flex justify-between">
              <dt className="text-muted">Criticality</dt>
              <dd className="capitalize">{data.criticality}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Pattern</dt>
              <dd>{data.pattern}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Days of cover</dt>
              <dd>{data.days_of_cover != null ? `${data.days_of_cover.toFixed(0)} days` : "-"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">On hand</dt>
              <dd>{data.on_hand.toLocaleString("en-IN")}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Reorder point</dt>
              <dd>{data.reorder_point.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Safety stock</dt>
              <dd>{data.safety_stock.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">AAC on record</dt>
              <dd>{data.aac_on_record ? formatQtyIndian(data.aac_on_record) : "Not set"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Proposed AAC</dt>
              <dd>{formatQtyIndian(data.proposed_aac)}</dd>
            </div>
          </dl>
          <Link href="/policy" className="text-action ts-small mt-3 inline-block">
            Change the policy rules behind this
          </Link>
        </div>
      ) : null}

      {tab === "history" ? (
        <div className="card overflow-hidden">
          <table className="w-full ts-body">
            <thead>
              <tr className="bg-surface ts-table-header text-muted text-left">
                <th className="px-4 h-9 font-semibold">Time</th>
                <th className="px-4 h-9 font-semibold">Actor</th>
                <th className="px-4 h-9 font-semibold">Action</th>
              </tr>
            </thead>
            <tbody>
              {history.map((e) => (
                <tr key={e.id} className="border-t border-line">
                  <td className="px-4 py-2 text-muted">{formatDecisionTime(e.ts)}</td>
                  <td className="px-4 py-2">{e.actor}</td>
                  <td className="px-4 py-2">{e.action.replace(/_/g, " ")}</td>
                </tr>
              ))}
              {history.length === 0 ? (
                <tr>
                  <td className="px-4 py-3 text-muted" colSpan={3}>
                    No recorded changes for this item yet.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      ) : null}

      {tab === "sources" ? (
        <div className="card p-5 max-w-md">
          <h2 className="ts-section font-semibold mb-3">What this page reads from</h2>
          <ul className="flex flex-col divide-y divide-line">
            {SOURCES_FOR_ITEM.map((s) => (
              <li key={s.system} className="flex justify-between items-center py-2 ts-body">
                <span>{s.label}</span>
                <Chip tone="violet">{s.system}</Chip>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {tab === "forecast" ? (
      <>
      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="ts-section font-semibold">Issues per month</h2>
            <ChartLegend hasSimilar={!!data.similar_item} aacMonthly={data.aac_on_record_monthly} />
          </div>
          <ForecastChart
            history={data.history}
            forecast={data.forecast}
            similarHistory={data.similar_item?.history}
            aacMonthly={data.aac_on_record_monthly}
          />
          <div className="grid grid-cols-4 gap-4 mt-4 pt-4 border-t border-line ts-body">
            <div>
              <div className="text-muted ts-table-header">Next month</div>
              <div className="font-semibold">{data.next_month_forecast.toFixed(0)}</div>
            </div>
            <div>
              <div className="text-muted ts-table-header">Likely range</div>
              <div className="font-semibold">
                {data.next_month_range_low.toFixed(0)} to {data.next_month_range_high.toFixed(0)}
              </div>
            </div>
            <div>
              <div className="text-muted ts-table-header">Model</div>
              <div className="font-semibold">{data.model}</div>
            </div>
            <div>
              <div className="text-muted ts-table-header">
                {data.similar_item ? "Match" : "Backtest accuracy"}
              </div>
              <div className="font-semibold">
                {data.similar_item ? `${data.similar_item.similarity_pct.toFixed(0)}%` : `${data.backtest_accuracy_pct.toFixed(0)}%`}
              </div>
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Cover</h2>
            <div className="ts-title">
              {data.days_of_cover != null ? data.days_of_cover.toFixed(0) : "-"}{" "}
              <span className="ts-body font-normal text-muted">{data.days_of_cover != null ? "days left" : "no forecast demand"}</span>
            </div>
            <dl className="flex flex-col gap-1 mt-3 ts-body">
              <div className="flex justify-between">
                <dt className="text-muted">On hand</dt>
                <dd>{data.on_hand.toLocaleString("en-IN")}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Reorder point</dt>
                <dd>{data.reorder_point.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Safety stock</dt>
                <dd>{data.safety_stock.toLocaleString("en-IN", { maximumFractionDigits: 0 })}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Open order</dt>
                <dd>
                  {data.open_order_qty
                    ? `${data.open_order_qty.toLocaleString("en-IN")} - ${formatShortDate(data.open_order_date)}${data.open_order_status === "late" ? ` (${data.open_order_late_days}d late)` : ""}`
                    : "None"}
                </dd>
              </div>
            </dl>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between">
              <h2 className="ts-section font-semibold">AAC</h2>
              {data.aac_change_pct != null ? (
                <Chip tone={data.aac_change_pct > 0.1 ? "fail" : data.aac_change_pct < -0.1 ? "pass" : "neutral"}>
                  {data.aac_change_pct > 0 ? "+" : ""}
                  {(data.aac_change_pct * 100).toFixed(0)}%
                </Chip>
              ) : data.aac_on_record == null ? (
                <Chip tone="pass">New</Chip>
              ) : null}
            </div>
            <div className="flex gap-6 mt-2">
              <div>
                <div className="text-muted ts-table-header">On record</div>
                <div className="font-semibold">{data.aac_on_record ? formatQtyIndian(data.aac_on_record) : "Not set"}</div>
              </div>
              <div>
                <div className="text-muted ts-table-header">Proposed</div>
                <div className="font-semibold">{formatQtyIndian(data.proposed_aac)}</div>
              </div>
            </div>
            {data.aac_reasons.length > 0 ? (
              <ul className="mt-3 flex flex-col gap-1 ts-body text-body list-disc list-inside">
                {data.aac_reasons.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            ) : null}
          </div>

          {data.pattern === "Seasonal" && Object.keys(data.drivers).length > 0 ? (
            <div className="card p-5">
              <h2 className="ts-section font-semibold mb-3">What drives this forecast</h2>
              {Object.entries(data.drivers).map(([key, pct]) => (
                <div key={key} className="mb-2">
                  <div className="flex justify-between ts-body mb-1">
                    <span>{DRIVER_LABELS[key] ?? key}</span>
                    <span>{pct.toFixed(0)}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-surface-2 overflow-hidden">
                    <div className="h-full bg-action rounded-full" style={{ width: `${Math.min(100, pct)}%` }} />
                  </div>
                </div>
              ))}
            </div>
          ) : null}
        </div>
      </div>

      {data.confidence_band === "Low" && data.confidence_reasons.length > 0 ? (
        <div className="card p-5">
          <h2 className="ts-section font-semibold mb-3">Why confidence is low</h2>
          <ul className="flex flex-col gap-1 ts-body text-body list-disc list-inside">
            {data.confidence_reasons.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        </div>
      ) : null}

      {data.similar_item ? (
        <div className="card p-5">
          <h2 className="ts-section font-semibold mb-3">Why this similar item</h2>
          <div className="flex flex-col gap-2 ts-body">
            {[
              { label: "Same use on the wagon", match: data.similar_item.same_wagon_use },
              { label: "Same depot and fleet", match: data.similar_item.same_family },
              { label: "Same vendor group", match: data.similar_item.same_vendor_group },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between">
                <span>{row.label}</span>
                <Chip tone={row.match ? "pass" : "neutral"}>{row.match ? "Match" : "Different"}</Chip>
              </div>
            ))}
          </div>
        </div>
      ) : null}
      </>
      ) : null}
    </div>
  );
}

function ChartLegend({ hasSimilar, aacMonthly }: { hasSimilar: boolean; aacMonthly: number | null }) {
  return (
    <div className="flex items-center gap-3 ts-small text-muted">
      <span className="flex items-center gap-1">
        <span className="inline-block w-3 h-0.5 bg-body" /> Issues
      </span>
      <span className="flex items-center gap-1">
        <span className="inline-block w-3 h-0.5 bg-action" /> Forecast
      </span>
      <span className="flex items-center gap-1">
        <span className="inline-block w-3 h-2 bg-action-bg" /> Likely range
      </span>
      {aacMonthly != null ? (
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-0.5 border-t border-dashed border-muted" /> AAC on record, {formatQtyIndian(aacMonthly)} a month
        </span>
      ) : null}
      {hasSimilar ? (
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-0.5 border-t border-dashed border-violet" /> Similar item
        </span>
      ) : null}
    </div>
  );
}
