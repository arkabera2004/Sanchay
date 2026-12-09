import { AppIcon } from "./AppIcon";
import type { IconName } from "@/lib/icons";
import type { ReactNode } from "react";

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: IconName;
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-12 px-6">
      <AppIcon name={icon} size="2xl" className="text-icon-quaternary mb-3" />
      <p className="text-heading-sm text-primary">{title}</p>
      {description && <p className="text-body-md text-tertiary mt-1 max-w-sm">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
