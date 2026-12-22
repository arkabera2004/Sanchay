import Link from "next/link";
import type { DepotsOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { coverTone } from "@/components/ui/CoverBar";
import { depotName } from "@/lib/format";

const TONE_BAR: Record<string, string> = { fail: "bg-fail", amber: "bg-amber", ink: "bg-pass" };

export function Depots({ data }: { data: DepotsOut }) {
  const underThirty = data.cards.filter((c) => c.below_reorder_count > 0).length;
  const withSurplus = data.cards.filter((c) => c.surplus_count > 0).length;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Depots</h1>
          <p className="text-body mt-1">Cover across {data.cards.length} depots. Surplus at one depot can close a shortage at another.</p>
        </div>
        <div className="flex gap-2">
          <Chip tone="fail">{underThirty} depots with items under 30 days</Chip>
          <Chip tone="pass">{withSurplus} depots with surplus</Chip>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4">
        {data.cards.map((card) => {
          const tone = coverTone(card.median_days_of_cover);
          return (
            <div
              key={card.depot_code}
              className={`card p-4 flex flex-col gap-2 ${card.below_reorder_count > 0 ? "bg-amber-bg/40 border-amber/30" : ""}`}
            >
              <div className="flex items-center justify-between">
                <span className="font-semibold ts-body">{card.name}</span>
                {card.below_reorder_count > 0 ? (
                  <Chip tone="fail">{card.below_reorder_count} below reorder</Chip>
                ) : card.surplus_count > 0 ? (
                  <Chip tone="pass">Surplus on {card.surplus_count} items</Chip>
                ) : null}
              </div>
              <span className="ts-small text-muted">Items held {card.items_held}</span>
              <div className="flex items-center gap-2">
                <div className="flex-1 h-1.5 rounded-full bg-surface-2 overflow-hidden">
                  <div className={`h-full rounded-full ${TONE_BAR[tone]}`} style={{ width: `${Math.min(100, (card.median_days_of_cover / 120) * 100)}%` }} />
                </div>
                <span className="ts-small font-semibold">{card.median_days_of_cover.toFixed(0)} days</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="card p-5">
        <h2 className="ts-section font-semibold mb-3">Transfer opportunities</h2>
        <table className="w-full ts-body">
          <thead>
            <tr className="ts-table-header text-muted text-left">
              <th className="py-2 px-2 font-semibold">Item</th>
              <th className="py-2 px-2 font-semibold">From</th>
              <th className="py-2 px-2 font-semibold">To</th>
              <th className="py-2 px-2 font-semibold text-right">Quantity</th>
              <th className="py-2 px-2 font-semibold text-right">Days of cover gained</th>
              <th className="py-2 px-2 font-semibold" />
            </tr>
          </thead>
          <tbody>
            {data.transfer_opportunities.map((t) => (
              <tr key={t.proposal_id} className="border-t border-line">
                <td className="py-2.5 px-2">{t.description}</td>
                <td className="py-2.5 px-2">{depotName(t.from_depot)}</td>
                <td className="py-2.5 px-2">{depotName(t.to_depot)}</td>
                <td className="py-2.5 px-2 text-right">{t.quantity.toLocaleString("en-IN")}</td>
                <td className="py-2.5 px-2 text-right text-pass">+{t.days_of_cover_gained.toFixed(0)} days</td>
                <td className="py-2.5 px-2 text-right">
                  <Link href={`/proposals/${t.proposal_id}`} className="btn-secondary inline-block">
                    Open proposal
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
