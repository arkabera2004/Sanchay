"use client";

import { useRef, useState } from "react";
import { askBodham, type AskResult } from "@/lib/actions";
import { useFocusTrap } from "@/lib/useFocusTrap";
import { AppIcon } from "@/components/ui/icons";

const FIGURE_LABELS: Record<string, string> = {
  on_hand: "Stock on hand",
  days_of_cover: "Days of cover",
  reorder_point: "Reorder point",
};

function figureRows(figures: Record<string, unknown>): { label: string; value: string }[] {
  const rows: { label: string; value: string }[] = [];
  for (const [k, v] of Object.entries(figures)) {
    if (k === "days_without_stock_low" || k === "days_without_stock_high") continue;
    if (typeof v !== "number") continue;
    rows.push({ label: FIGURE_LABELS[k] ?? k, value: Math.round(v).toLocaleString("en-IN") });
  }
  if (figures.days_without_stock_low != null && figures.days_without_stock_high != null) {
    rows.push({
      label: "Days without stock if nothing changes",
      value: `${Math.round(figures.days_without_stock_low as number)} to ${Math.round(figures.days_without_stock_high as number)}`,
    });
  }
  return rows;
}

export function BodhamPanel({ pl, depot, itemDescription }: { pl: string; depot: string; itemDescription: string }) {
  const [open, setOpen] = useState(false);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [asked, setAsked] = useState<{ question: string; result: AskResult }[]>([]);
  const panelRef = useRef<HTMLDivElement>(null);
  useFocusTrap(panelRef, () => setOpen(false), open);

  async function ask(q: string) {
    if (!q.trim()) return;
    setLoading(true);
    try {
      const res = await askBodham(q, pl, depot);
      setAsked((a) => [...a, { question: q, result: res }]);
      setQuestion("");
    } finally {
      setLoading(false);
    }
  }

  const last = asked[asked.length - 1];

  return (
    <>
      <button className="btn-secondary" onClick={() => setOpen(true)}>
        Ask Bodham about this item
      </button>
      {open ? (
        <div className="fixed inset-0 z-40 flex justify-end" role="presentation">
          <button aria-label="Close" className="absolute inset-0 bg-ink/20" onClick={() => setOpen(false)} />
          <div
            ref={panelRef}
            role="dialog"
            aria-modal="true"
            aria-label="Ask Bodham"
            tabIndex={-1}
            className="relative w-[440px] max-w-full h-full bg-white border-l border-line flex flex-col outline-none"
          >
            <div className="flex items-center justify-between p-5 pb-0">
              <div className="flex items-baseline gap-2">
                <h2 className="ts-section font-semibold">Ask Bodham</h2>
                <span className="ts-small text-muted">about {itemDescription}</span>
              </div>
              <button aria-label="Close" className="text-muted" onClick={() => setOpen(false)}>
                <AppIcon name="close" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-5 flex flex-col gap-4">
              {asked.map((a, i) => (
                <div key={i} className="flex flex-col gap-3">
                  <div className="self-end max-w-[85%] rounded-lg bg-ink text-white px-3 py-2 ts-body">{a.question}</div>
                  <p className="ts-body">{a.result.answer}</p>
                  {figureRows(a.result.figures).length > 0 ? (
                    <div className="card p-3">
                      <h3 className="ts-small font-semibold mb-2">What it means</h3>
                      <dl className="flex flex-col gap-1 ts-body">
                        {figureRows(a.result.figures).map((r) => (
                          <div key={r.label} className="flex justify-between">
                            <dt className="text-muted">{r.label}</dt>
                            <dd>{r.value}</dd>
                          </div>
                        ))}
                      </dl>
                    </div>
                  ) : null}
                  {a.result.sources.length > 0 ? (
                    <div className="flex flex-wrap gap-1">
                      {a.result.sources.map((s, si) => (
                        <span key={si} className="chip bg-surface-2 text-body">
                          {s.source}
                        </span>
                      ))}
                    </div>
                  ) : null}
                  {a.result.proposal_id != null ? (
                    <a href={`/proposals/${a.result.proposal_id}`} className="text-action ts-body font-medium">
                      Open proposal PR-{String(a.result.proposal_id).padStart(4, "0")}
                    </a>
                  ) : null}
                </div>
              ))}
              {last?.result.follow_ups.length ? (
                <div className="flex flex-col gap-1">
                  {last.result.follow_ups.map((f) => (
                    <button
                      key={f}
                      className="text-left ts-body text-action hover:underline"
                      onClick={() => void ask(f)}
                    >
                      {f}
                    </button>
                  ))}
                </div>
              ) : null}
            </div>

            <div className="p-5 pt-0">
              <div className="flex items-center gap-2">
                <input
                  className="flex-1 h-9 px-3 rounded-full border border-line ts-body"
                  placeholder="Ask about this item"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && void ask(question)}
                />
                <button
                  aria-label="Send"
                  className="w-9 h-9 shrink-0 rounded-full bg-action text-white flex items-center justify-center disabled:opacity-50"
                  onClick={() => void ask(question)}
                  disabled={loading}
                >
                  <AppIcon name="send" />
                </button>
              </div>
              <p className="ts-small text-muted mt-2">Every answer links to the records it used.</p>
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
}
