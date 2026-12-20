export function StubPage({ title }: { title: string }) {
  return (
    <div className="flex flex-col gap-2">
      <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em]">{title}</h1>
      <p className="text-muted">Not built yet in this pass of Stage 7.</p>
    </div>
  );
}
