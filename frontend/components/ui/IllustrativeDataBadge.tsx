import { AppIcon } from "./AppIcon";

/** Marks any number/table/chart backed by synthetic seed data, per the master prompt's labeling rule. */
export function IllustrativeDataBadge() {
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-[var(--feedback-neutral-background)] px-2 py-0.5 text-caption text-neutral">
      <AppIcon name="info" size="xs" />
      Illustrative data
    </span>
  );
}
