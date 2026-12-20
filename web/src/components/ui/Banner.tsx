type BannerTone = "amber" | "fail" | "pass" | "violet" | "neutral";

const TONE_BG: Record<BannerTone, string> = {
  amber: "bg-amber-bg border-amber/30",
  fail: "bg-fail-bg border-fail/30",
  pass: "bg-pass-bg border-pass/30",
  violet: "bg-violet-bg border-violet/30",
  neutral: "bg-surface-2 border-line",
};

const TONE_TEXT: Record<BannerTone, string> = {
  amber: "text-amber",
  fail: "text-fail",
  pass: "text-pass",
  violet: "text-violet",
  neutral: "text-ink",
};

export function Banner({
  tone,
  title,
  children,
  actions,
}: {
  tone: BannerTone;
  title: string;
  children?: React.ReactNode;
  actions?: React.ReactNode;
}) {
  return (
    <div className={`rounded-xl border px-4 py-3 ${TONE_BG[tone]}`}>
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className={`font-semibold text-[13px] ${TONE_TEXT[tone]}`}>{title}</p>
          {children ? <div className="text-[13px] text-body mt-1">{children}</div> : null}
        </div>
        {actions ? <div className="flex gap-2 shrink-0">{actions}</div> : null}
      </div>
    </div>
  );
}
