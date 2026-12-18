"use client";

import { useState } from "react";
import Link from "next/link";
import { api, type BodhamAnswer } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";

interface Turn {
  question: string;
  answer: BodhamAnswer;
}

const SUGGESTED_QUESTIONS = [
  "What's going on with PL-00231?",
  "Any critical brake block shortages?",
  "What's the forecast accuracy looking like?",
];

export default function BodhamPage() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [asking, setAsking] = useState(false);

  async function ask(text: string = question) {
    if (!text.trim()) return;
    setAsking(true);
    try {
      const answer = await api.bodhamAsk(text);
      setTurns((prev) => [...prev, { question: text, answer }]);
      setQuestion("");
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="px-4 py-6 md:p-8 space-y-4 flex flex-col h-full">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Ask Bodham</h1>
        <IllustrativeDataBadge />
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto">
        {turns.length === 0 && (
          <div className="space-y-3">
            <p className="text-body-md text-tertiary">
              Try one of these, or ask your own — every answer links to the records it used.
            </p>
            <div className="flex gap-2 flex-wrap">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => ask(q)}
                  disabled={asking}
                  className="text-label-sm text-secondary bg-action hover:bg-raised rounded-full px-3 py-1.5 transition-colors duration-150"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        {turns.map((turn, idx) => (
          <div key={idx} className="space-y-2">
            <p className="text-body-md text-secondary self-end">{turn.question}</p>
            <Card>
              <p className="text-body-md text-primary">{turn.answer.answer}</p>
              {turn.answer.record_refs.length > 0 && (
                <div className="flex gap-2 flex-wrap mt-3">
                  {turn.answer.record_refs.map((ref, refIdx) =>
                    typeof ref.route === "string" ? (
                      <Link
                        key={refIdx}
                        href={ref.route}
                        className="text-caption text-secondary bg-action hover:bg-raised rounded-full px-2 py-0.5 transition-colors duration-150"
                      >
                        {String(ref.type)} #{String(ref.id)}
                      </Link>
                    ) : (
                      <span key={refIdx} className="text-caption text-tertiary bg-action rounded-full px-2 py-0.5">
                        {String(ref.type)} #{String(ref.id)}
                      </span>
                    ),
                  )}
                </div>
              )}
            </Card>
          </div>
        ))}
      </div>

      <div className="flex gap-2">
        <input
          aria-label="Ask Bodham a question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && ask()}
          placeholder="Ask about any item, exception, or proposal…"
          className="flex-1 h-10 px-3 rounded-lg bg-action text-body-md text-primary placeholder:text-tertiary outline-none border border-transparent focus-visible:border-active"
        />
        <Button onClick={() => ask()} disabled={asking}>
          <AppIcon name="bodham" size="sm" />
          {asking ? "Asking…" : "Ask"}
        </Button>
      </div>
    </div>
  );
}
