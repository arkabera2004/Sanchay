export function StatCard({
  label,
  value,
  subtext,
  tone = "neutral",
}: {
  label: string;
  value: string;
  subtext?: string;
  tone?: "neutral" | "fail" | "pass";
}) {
  const subtextClass = tone === "fail" ? "text-fail" : tone === "pass" ? "text-pass" : "text-muted";
  return (
    <div className="card px-5 py-4 flex flex-col gap-1">
      <span className="text-[12px] text-muted">{label}</span>
      <span className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em] text-ink">{value}</span>
      {subtext ? <span className={`text-[12px] ${subtextClass}`}>{subtext}</span> : null}
    </div>
  );
}
