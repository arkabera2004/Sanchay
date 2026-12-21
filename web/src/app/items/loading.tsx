export default function ItemsLoading() {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">Items</h1>
        <p className="text-muted mt-1 flex items-center gap-2">
          <span className="w-3 h-3 rounded-full border-2 border-line border-t-action animate-spin inline-block" />
          Reading 2,840 item and depot pairs
        </p>
      </div>
      <div className="flex gap-2">
        {[180, 90, 90, 100].map((w, i) => (
          <div key={i} className="h-9 rounded-md bg-surface-2 animate-pulse" style={{ width: w }} />
        ))}
      </div>
      <div className="card overflow-hidden">
        <div className="h-9 bg-surface" />
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="flex items-center gap-6 px-4 h-14 border-t border-line">
            {[160, 60, 70, 80, 90, 90, 70, 60].map((w, j) => (
              <div key={j} className="h-3 rounded bg-surface-2 animate-pulse" style={{ width: w }} />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
