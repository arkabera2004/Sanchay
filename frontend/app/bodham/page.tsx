"use client";

import { useState } from "react";
import { api, type BodhamAnswer } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";

interface Turn {
  question: string;
  answer: BodhamAnswer;
}

export default function BodhamPage() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [asking, setAsking] = useState(false);

  async function ask() {
    if (!question.trim()) return;
    setAsking(true);
    try {
      const answer = await api.bodhamAsk(question);
      setTurns((prev) => [...prev, { question, answer }]);
      setQuestion("");
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="px-4 py-6 md:p-8 space-y-4 flex flex-col h-full">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Ask Bodham</h1>
        <IllustrativeDataBadge />
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto">
        {turns.length === 0 && (
          <p className="text-body-md text-tertiary">
            Try: &quot;What&apos;s going on with PL-00231?&quot; — every answer links to the records it used.
          </p>
        )}
        {turns.map((turn, idx) => (
          <div key={idx} className="space-y-2">
            <p className="text-body-md text-secondary self-end">{turn.question}</p>
            <Card>
              <p className="text-body-md text-primary">{turn.answer.answer}</p>
              {turn.answer.record_refs.length > 0 && (
                <div className="flex gap-2 flex-wrap mt-3">
                  {turn.answer.record_refs.map((ref, refIdx) => (
                    <span key={refIdx} className="text-caption text-tertiary bg-action rounded-full px-2 py-0.5">
                      {String(ref.type)} #{String(ref.id)}
                    </span>
                  ))}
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
        <Button onClick={ask} disabled={asking}>
          <AppIcon name="bodham" size="sm" />
          {asking ? "Asking…" : "Ask"}
        </Button>
      </div>
    </div>
  );
}
