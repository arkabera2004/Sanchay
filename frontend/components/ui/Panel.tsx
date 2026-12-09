import type { ReactNode } from "react";
import { Card } from "./Card";

export function Panel({ children, className }: { children: ReactNode; className?: string }) {
  return <Card className={className}>{children}</Card>;
}

export function PanelHeader({
  title,
  hint,
  right,
}: {
  title: string;
  hint?: string;
  right?: ReactNode;
}) {
  return (
    <div className="flex items-start justify-between mb-3">
      <div>
        <h3 className="text-heading-sm text-primary">{title}</h3>
        {hint && <p className="text-caption text-tertiary mt-0.5">{hint}</p>}
      </div>
      {right}
    </div>
  );
}
