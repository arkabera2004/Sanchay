import Link from "next/link";
import type { ItemDetailOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { Banner } from "@/components/ui/Banner";
import { ForecastChart } from "@/components/sanchay/ForecastChart";
import { BodhamPanel } from "@/components/sanchay/BodhamPanel";
import { MarkReviewedButton } from "@/components/sanchay/MarkReviewedButton";

function formatMoney(n: number) {
  return `Rs ${n.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
}

export function ItemDetail({ data }: { data: ItemDetailOut }) {
  const confidenceTone = data.confidence_band === "High" ? "pass" : data.confidence_band === "Medium" ? "amber" : "fail";

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center justify-between">
        <div>
          <Link href="/items" className="text-[12px] text-muted hover:underline">
            Items
          </Link>
          <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">{data.description}</h1>
          <div className="flex items-center gap-2 mt-1 text-[13px] text-muted">
            <span>
              PL {data.pl_number} - {data.depot_code}
            </span>
            {data.tags.map((t) => (
              <Chip key={t}>{t}</Chip>
            ))}
            <Chip>{data.pattern}</Chip>
            <Chip tone={confidenceTone}>{data.confidence_band} confidence</Chip>
          </div>
        </div>
        <div className="flex gap-2">
          <BodhamPanel pl={data.pl_number} depot={data.depot_code} />
        </div>
      </div>

      {data.confidence_band === "Low" ? (
        <Banner
          tone="amber"
          title={`Low confidence: this forecast was right only ${data.backtest_accuracy_pct.toFixed(0)}% of the time in the backtest`}
          actions={<MarkReviewedButton pl={data.pl_number} depot={data.depot_code} />}
        >
          Treat the number as a guide and check by hand.
        </Banner>
      ) : null}

      {data.similar_item ? (
        <Banner tone="violet" title="No issue history yet - the forecast is borrowed from a similar item">
          {data.similar_item.reason}
        </Banner>
      ) : null}

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="card p-5">
          <h2 className="text-[15px] font-semibold mb-3">Issues per month</h2>
          <ForecastChart
            history={data.history}
            forecast={data.forecast}
            similarHistory={data.similar_item?.history}
            aacMonthly={data.aac_on_record_monthly}
          />
          <div className="grid grid-cols-4 gap-4 mt-4 pt-4 border-t border-line text-[13px]">
            <div>
              <div className="text-muted text-[11px] uppercase tracking-[0.04em]">Next month</div>
              <div className="font-semibold">{data.next_month_forecast.toFixed(0)}</div>
            </div>
            <div>
              <div className="text-muted text-[11px] uppercase tracking-[0.04em]">Likely range</div>
              <div className="font-semibold">
                {data.next_month_range_low.toFixed(0)} to {data.next_month_range_high.toFixed(0)}
              </div>
            </div>
            <div>
              <div className="text-muted text-[11px] uppercase tracking-[0.04em]">Model</div>
              <div className="font-semibold">{data.model}</div>
            </div>
            <div>
              <div className="text-muted text-[11px] uppercase tracking-[0.04em]">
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
            <h2 className="text-[15px] font-semibold mb-3">Cover</h2>
            <div className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">
              {data.days_of_cover != null ? data.days_of_cover.toFixed(0) : "-"}{" "}
              <span className="text-[13px] font-normal text-muted">{data.days_of_cover != null ? "days left" : "no forecast demand"}</span>
            </div>
            <dl className="flex flex-col gap-1 mt-3 text-[13px]">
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
                    ? `${data.open_order_qty.toLocaleString("en-IN")} - ${data.open_order_date}${data.open_order_status === "late" ? ` (${data.open_order_late_days}d late)` : ""}`
                    : "None"}
                </dd>
              </div>
            </dl>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-[15px] font-semibold">AAC</h2>
              {data.aac_change_pct != null ? (
                <Chip tone={data.aac_change_pct > 0.1 ? "fail" : data.aac_change_pct < -0.1 ? "pass" : "neutral"}>
                  {data.aac_change_pct > 0 ? "+" : ""}
                  {(data.aac_change_pct * 100).toFixed(0)}%
                </Chip>
              ) : null}
            </div>
            <div className="flex gap-6 mt-2">
              <div>
                <div className="text-muted text-[11px]">On record</div>
                <div className="font-semibold">{data.aac_on_record ? formatMoney(data.aac_on_record) : "Not set"}</div>
              </div>
              <div>
                <div className="text-muted text-[11px]">Proposed</div>
                <div className="font-semibold">{formatMoney(data.proposed_aac)}</div>
              </div>
            </div>
            {data.aac_reasons.length > 0 ? (
              <ul className="mt-3 flex flex-col gap-1 text-[13px] text-body list-disc list-inside">
                {data.aac_reasons.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            ) : null}
          </div>

          {data.pattern === "Seasonal" && Object.keys(data.drivers).length > 0 ? (
            <div className="card p-5">
              <h2 className="text-[15px] font-semibold mb-3">What drives this forecast</h2>
              {Object.entries(data.drivers).map(([key, pct]) => (
                <div key={key} className="mb-2">
                  <div className="flex justify-between text-[13px] mb-1">
                    <span>{key}</span>
                    <span>{(pct * 100).toFixed(0)}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-surface-2 overflow-hidden">
                    <div className="h-full bg-action rounded-full" style={{ width: `${pct * 100}%` }} />
                  </div>
                </div>
              ))}
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}
