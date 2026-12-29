"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import type { PolicyOut } from "@/lib/api";
import { savePolicyDraft, sendPolicyDraft, previewPolicyDraft, type PolicyPreview } from "@/lib/actions";
import { RadioDot } from "@/components/ui/RadioDot";
import { formatMoneyIndian, formatShortDate } from "@/lib/format";

function humanizeAction(action: string): string {
  return action.charAt(0).toUpperCase() + action.slice(1).replace(/_/g, " ");
}

const CRITICALITY_META: Record<string, { label: string; description: string; review: string }> = {
  safety: { label: "Safety", description: "A shortage stops a wagon", review: "Weekly" },
  vital: { label: "Vital", description: "A stop is costly but not immediate", review: "Weekly" },
  essential: { label: "Essential", description: "Delay hurts but can be absorbed", review: "Every two weeks" },
  desirable: { label: "Desirable", description: "Stock can run low for a while", review: "Monthly" },
};

type ServiceLevelDict = Record<string, { value: number; source: string }>;
type MaxCoverDict = Record<string, { value: number; source: string }>;

export function Policy({ data }: { data: PolicyOut }) {
  const router = useRouter();
  const serviceLevels = data.policy.service_level_by_criticality as ServiceLevelDict;
  const maxCovers = data.policy.max_cover_days_by_criticality as MaxCoverDict;
  const leadTimeSource = (data.policy.lead_time_source as { value: string }).value;
  const horizon = (data.policy.forecast_horizon_months as { value: number }).value;
  const roundTo = (data.policy.round_order_qty_to as { value: string }).value;
  const smallestChange = (data.policy.smallest_change_worth_raising_pct_of_aac as { value: number }).value;

  const [edited, setEdited] = useState<Record<string, number>>(
    Object.fromEntries(Object.entries(serviceLevels).map(([k, v]) => [k, v.value])),
  );
  const [saving, setSaving] = useState(false);
  const [preview, setPreview] = useState<PolicyPreview | null>(null);
  const [sent, setSent] = useState(false);

  async function saveDraft() {
    setSaving(true);
    await savePolicyDraft(edited);
    try {
      const p = await previewPolicyDraft();
      setPreview(p);
    } catch {
      setPreview(null);
    }
    setSaving(false);
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Stock policy</h1>
          <p className="text-body mt-1">The rules used to set safety stock and reorder points. A change takes effect after the controlling officer approves it.</p>
        </div>
        <div className="flex gap-2">
          <button className="btn-secondary" disabled={saving} onClick={saveDraft}>
            {saving ? "Saving..." : "Save as draft"}
          </button>
          <button
            className="btn-primary"
            onClick={async () => {
              await sendPolicyDraft();
              setSent(true);
              router.refresh();
            }}
          >
            Send for approval
          </button>
        </div>
      </div>
      {sent ? <div className="card px-3 py-2 ts-body text-pass">Sent for approval</div> : null}

      <div className="grid grid-cols-[2fr_1fr] gap-4">
        <div className="flex flex-col gap-4">
          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Service level by criticality</h2>
            <table className="w-full ts-body">
              <thead>
                <tr className="ts-table-header text-muted text-left">
                  <th className="py-2 px-2 font-semibold">Class</th>
                  <th className="py-2 px-2 font-semibold">Service level</th>
                  <th className="py-2 px-2 font-semibold">Review</th>
                  <th className="py-2 px-2 font-semibold">Most cover allowed</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(serviceLevels).map(([key, sl]) => {
                  const meta = CRITICALITY_META[key] ?? { label: key, description: "", review: "-" };
                  return (
                    <tr key={key} className="border-t border-line">
                      <td className="py-3 px-2">
                        <div className="font-medium">{meta.label}</div>
                        <div className="text-muted ts-small">{meta.description}</div>
                      </td>
                      <td className="py-3 px-2">
                        <input
                          type="number"
                          aria-label={`Service level for ${meta.label}`}
                          className="w-20 h-8 px-2 rounded-md border border-line ts-body"
                          value={Math.round(edited[key] * 100)}
                          onChange={(e) => setEdited((s) => ({ ...s, [key]: Number(e.target.value) / 100 }))}
                        />
                        %{" "}
                        {edited[key] !== sl.value ? <span className="text-amber ts-table-header">was {Math.round(sl.value * 100)}%</span> : null}
                      </td>
                      <td className="py-3 px-2">{meta.review}</td>
                      <td className="py-3 px-2">{maxCovers[key]?.value ?? "-"} days</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Lead time used</h2>
            <div className="flex flex-col gap-2">
              <label className={`border rounded-lg p-3 flex gap-2 ${leadTimeSource === "purti" ? "border-action bg-action-bg/40" : "border-line"}`}>
                <RadioDot checked={leadTimeSource === "purti"} />
                <div>
                  <div className="font-medium ts-body">Real lead time from Purti</div>
                  <div className="text-muted ts-small">Per vendor, with its spread. Updated each week.</div>
                </div>
              </label>
              <label className={`border rounded-lg p-3 flex gap-2 ${leadTimeSource !== "purti" ? "border-action bg-action-bg/40" : "border-line"}`}>
                <RadioDot checked={leadTimeSource !== "purti"} />
                <div>
                  <div className="font-medium ts-body">Fixed lead time from the purchase order</div>
                  <div className="text-muted ts-small">The figure assumed today.</div>
                </div>
              </label>
            </div>
          </div>

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Forecast horizon and rounding</h2>
            <dl className="flex flex-col gap-2 ts-body">
              <div className="flex justify-between">
                <dt className="text-muted">Forecast horizon</dt>
                <dd>{horizon} months</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Round order quantity to</dt>
                <dd className="capitalize">{String(roundTo).replace("_", " ")}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Smallest change worth raising</dt>
                <dd>{(smallestChange * 100).toFixed(0)}% of AAC</dd>
              </div>
            </dl>
          </div>
        </div>

        <div className="flex flex-col gap-4">
          {preview ? (
            <div className="card p-5 bg-amber-bg/40">
              <h2 className="ts-section font-semibold mb-1">If this draft is applied</h2>
              <div className="ts-body text-muted mb-3">{preview.items_changed} items change</div>
              <dl className="flex flex-col gap-2 ts-body">
                <div className="flex justify-between">
                  <dt>Safety stock in total</dt>
                  <dd>{preview.safety_stock_pct_change > 0 ? "+" : ""}{preview.safety_stock_pct_change.toFixed(1)}%</dd>
                </div>
                <div className="flex justify-between">
                  <dt>Items newly below reorder point</dt>
                  <dd>{preview.items_newly_below_reorder_point}</dd>
                </div>
                <div className="flex justify-between">
                  <dt>Stock value held</dt>
                  <dd>
                    {preview.stock_value_delta_rs > 0 ? "+" : ""}
                    {formatMoneyIndian(preview.stock_value_delta_rs)}
                  </dd>
                </div>
              </dl>
              <p className="ts-table-header text-muted mt-2">Preview from last night&apos;s data.</p>
            </div>
          ) : null}

          <div className="card p-5">
            <h2 className="ts-section font-semibold mb-3">Change history</h2>
            <div className="flex flex-col divide-y divide-line">
              {data.change_history.map((h, i) => (
                <div key={i} className="py-2 ts-body">
                  <div className="text-muted ts-small">{formatShortDate(h.ts as string)}</div>
                  <div>{humanizeAction(h.action as string)}</div>
                </div>
              ))}
              {data.change_history.length === 0 ? <p className="text-muted ts-body py-2">No changes yet.</p> : null}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
