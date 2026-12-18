export function StubPage({ title, note }: { title: string; note: string }) {
  return (
    <div className="p-8">
      <h1 className="text-display-page font-display text-primary">{title}</h1>
      <p className="text-body-md text-tertiary mt-2">{note}</p>
    </div>
  );
}
