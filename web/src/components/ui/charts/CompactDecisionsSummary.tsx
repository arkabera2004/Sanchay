/** U4 - when there are too few decisions for a weekly trend to mean
 * anything (fewer than 3 total), a big mostly-empty StackedBar reads
 * as broken, not "not much happened yet". One 100%-wide bar in the
 * three decision colours, plus a muted note, says the same thing
 * honestly in a quarter of the space. */
export function CompactDecisionsSummary({
  approved,
  changed,
  rejected,
}: {
  approved: number;
  changed: number;
  rejected: number;
}) {
  const total = approved + changed + rejected;
  const pct = (n: number) => (total > 0 ? (n / total) * 100 : 0);

  return (
    <div className="flex flex-col gap-3">
      <p className="ts-body">
        <span className="font-semibold">{total} {total === 1 ? "decision" : "decisions"} so far</span>
        {total > 0 ? ` · ${approved} approved · ${changed} changed · ${rejected} rejected` : ""}
      </p>
      {total > 0 ? (
        <div className="w-full h-3 rounded-full overflow-hidden flex bg-surface-2" role="img" aria-label={`${approved} approved, ${changed} changed, ${rejected} rejected`}>
          <span style={{ width: `${pct(approved)}%`, backgroundColor: "var(--color-pass)" }} title={`Approved: ${approved}`} />
          <span style={{ width: `${pct(changed)}%`, backgroundColor: "var(--color-amber)" }} title={`Changed: ${changed}`} />
          <span style={{ width: `${pct(rejected)}%`, backgroundColor: "var(--color-fail)" }} title={`Rejected: ${rejected}`} />
        </div>
      ) : null}
      <p className="ts-small text-muted">A weekly trend appears after 3 weeks of decisions.</p>
    </div>
  );
}
