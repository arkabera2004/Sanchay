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
      <span className="ts-small text-muted">{label}</span>
      <span className="ts-title text-ink">{value}</span>
      {subtext ? <span className={`ts-small ${subtextClass}`}>{subtext}</span> : null}
    </div>
  );
}
