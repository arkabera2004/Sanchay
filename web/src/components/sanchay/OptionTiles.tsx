import type { ProposalOptionOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { formatMoneyIndian } from "@/lib/format";

function riskTone(risk: string): "pass" | "amber" | "fail" {
  if (risk === "low") return "pass";
  if (risk === "medium") return "amber";
  return "fail";
}

function sentenceCase(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

export function OptionTiles({ options }: { options: ProposalOptionOut[] }) {
  return (
    <div className="grid grid-cols-3 gap-3">
      {options.map((opt) => (
        <div key={opt.label} className={`card p-4 flex flex-col gap-2 ${opt.recommended ? "border-action border-2" : ""}`}>
          <div className="flex items-center justify-between">
            <span className="font-semibold ts-body">{sentenceCase(opt.label)}</span>
            {opt.recommended ? <Chip tone="action">Recommended</Chip> : null}
          </div>
          <dl className="flex flex-col gap-1 ts-body">
            <div className="flex justify-between">
              <dt className="text-muted">Days without stock</dt>
              <dd>
                {opt.days_without_stock_low.toFixed(0)}-{opt.days_without_stock_high.toFixed(0)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Cost now</dt>
              <dd>{formatMoneyIndian(opt.cost_now)}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-muted">Wagons held up</dt>
              <dd>{opt.wagons_held_up}</dd>
            </div>
            <div className="flex justify-between items-center">
              <dt className="text-muted">Risk</dt>
              <dd>
                <Chip tone={riskTone(opt.risk)}>{sentenceCase(opt.risk)}</Chip>
              </dd>
            </div>
          </dl>
        </div>
      ))}
    </div>
  );
}
