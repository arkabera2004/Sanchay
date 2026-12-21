export function AccuracyBar({ pct }: { pct: number }) {
  return (
    <div className="flex items-center gap-2 w-32">
      <div className="flex-1 h-1.5 rounded-full bg-surface-2 overflow-hidden">
        <div className="h-full rounded-full bg-action" style={{ width: `${Math.min(100, Math.max(0, pct))}%` }} />
      </div>
      <span className="text-[12px] w-9 text-right">{pct.toFixed(0)}%</span>
    </div>
  );
}
