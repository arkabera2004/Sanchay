export function SkeletonBlock({ w = "100%", h = 14 }: { w?: number | string; h?: number }) {
  return <div className="rounded bg-surface-2 animate-pulse" style={{ width: w, height: h }} />;
}

export function SkeletonPage({ title, rows = 8 }: { title: string; rows?: number }) {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">{title}</h1>
        <p className="text-muted mt-1 flex items-center gap-2">
          <span className="w-3 h-3 rounded-full border-2 border-line border-t-action animate-spin inline-block" />
          Loading
        </p>
      </div>
      <div className="card overflow-hidden">
        <div className="h-9 bg-surface" />
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="flex items-center gap-6 px-4 h-14 border-t border-line">
            {[160, 80, 90, 90, 70].map((w, j) => (
              <SkeletonBlock key={j} w={w} />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
