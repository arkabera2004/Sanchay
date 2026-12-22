export function StubPage({ title }: { title: string }) {
  return (
    <div className="flex flex-col gap-2">
      <h1 className="ts-title">{title}</h1>
      <p className="text-muted">Not built yet in this pass of Stage 7.</p>
    </div>
  );
}
