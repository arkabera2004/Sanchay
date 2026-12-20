type ChipTone = "neutral" | "pass" | "fail" | "amber" | "violet" | "action";

const TONE_CLASSES: Record<ChipTone, string> = {
  neutral: "bg-surface-2 text-body",
  pass: "bg-pass-bg text-pass",
  fail: "bg-fail-bg text-fail",
  amber: "bg-amber-bg text-amber",
  violet: "bg-violet-bg text-violet",
  action: "bg-action-bg text-action",
};

export function Chip({ children, tone = "neutral" }: { children: React.ReactNode; tone?: ChipTone }) {
  return <span className={`chip ${TONE_CLASSES[tone]}`}>{children}</span>;
}
