export interface Segment {
  value: number;
  className: string;
}

export function SegmentBar({ segments }: { segments: Segment[] }) {
  const total = segments.reduce((sum, s) => sum + s.value, 0) || 1;
  return (
    <div className="flex h-2 w-full overflow-hidden rounded-full bg-action">
      {segments.map((s, i) => (
        <div key={i} className={s.className} style={{ width: `${(s.value / total) * 100}%` }} />
      ))}
    </div>
  );
}
