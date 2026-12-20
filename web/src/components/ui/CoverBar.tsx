export function coverTone(days: number): "fail" | "amber" | "ink" {
  if (days < 30) return "fail";
  if (days < 60) return "amber";
  return "ink";
}

const TONE_TEXT: Record<string, string> = { fail: "text-fail", amber: "text-amber", ink: "text-ink" };
const TONE_BG: Record<string, string> = { fail: "bg-fail", amber: "bg-amber", ink: "bg-ink" };

export function CoverBar({ days, max = 120 }: { days: number; max?: number }) {
  const tone = coverTone(days);
  const pct = Math.min(100, (days / max) * 100);
  return (
    <div className="flex items-center gap-2 w-28">
      <div className="flex-1 h-1.5 rounded-full bg-surface-2 overflow-hidden">
        <div className={`h-full rounded-full ${TONE_BG[tone]}`} style={{ width: `${pct}%` }} />
      </div>
      <span className={`text-[12px] w-9 text-right ${TONE_TEXT[tone]}`}>{days.toFixed(0)}d</span>
    </div>
  );
}
