"use client";

import { useState } from "react";
import { askBodham, type AskResult } from "@/lib/actions";

export function BodhamPanel({ pl, depot }: { pl: string; depot: string }) {
  const [open, setOpen] = useState(false);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AskResult | null>(null);

  async function ask() {
    if (!question.trim()) return;
    setLoading(true);
    try {
      const res = await askBodham(question, pl, depot);
      setResult(res);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <button className="btn-secondary" onClick={() => setOpen(true)}>
        Ask Bodham about this item
      </button>
      {open ? (
        <div className="fixed inset-0 z-40 flex justify-end">
          <button aria-label="Close" className="absolute inset-0 bg-ink/20" onClick={() => setOpen(false)} />
          <div className="relative w-[440px] max-w-full h-full bg-white border-l border-line flex flex-col p-5 gap-4 overflow-y-auto">
            <div className="flex items-center justify-between">
              <h2 className="text-[15px] font-semibold">Ask Bodham</h2>
              <button className="text-muted" onClick={() => setOpen(false)}>
                Close
              </button>
            </div>
            <div className="flex gap-2">
              <input
                className="flex-1 h-8 px-2 rounded-md border border-line text-[13px]"
                placeholder="Why is this forecast what it is?"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && ask()}
              />
              <button className="btn-primary" onClick={ask} disabled={loading}>
                {loading ? "Asking..." : "Ask"}
              </button>
            </div>
            {result ? (
              <div className="flex flex-col gap-3">
                <div className="card p-3 text-[13px]">{result.answer}</div>
                {Object.keys(result.figures).length > 0 ? (
                  <div className="card p-3">
                    <h3 className="text-[12px] font-semibold uppercase tracking-[0.04em] text-muted mb-2">Figures</h3>
                    <dl className="flex flex-col gap-1 text-[13px]">
                      {Object.entries(result.figures).map(([k, v]) => (
                        <div key={k} className="flex justify-between">
                          <dt className="text-muted">{k}</dt>
                          <dd>{String(v)}</dd>
                        </div>
                      ))}
                    </dl>
                  </div>
                ) : null}
                {result.sources.length > 0 ? (
                  <div className="flex flex-wrap gap-1">
                    {result.sources.map((s, i) => (
                      <span key={i} className="chip bg-surface-2 text-body">
                        {s.source}
                      </span>
                    ))}
                  </div>
                ) : null}
                {result.follow_ups.length > 0 ? (
                  <div className="flex flex-col gap-1">
                    {result.follow_ups.map((f) => (
                      <button
                        key={f}
                        className="text-left text-[13px] text-action hover:underline"
                        onClick={() => {
                          setQuestion(f);
                          void ask();
                        }}
                      >
                        {f}
                      </button>
                    ))}
                  </div>
                ) : null}
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
    </>
  );
}
