import Link from "next/link";

export function SegmentedTabs({
  tabs,
  active,
  hrefFor,
}: {
  tabs: { key: string; label: string; count?: number }[];
  active: string;
  hrefFor: (key: string) => string;
}) {
  return (
    <div className="flex gap-1 border-b border-line">
      {tabs.map((tab) => (
        <Link
          key={tab.key}
          href={hrefFor(tab.key)}
          className={`px-3 py-2 ts-body border-b-2 -mb-px ${
            active === tab.key ? "border-action text-action font-semibold" : "border-transparent text-body hover:text-ink"
          }`}
        >
          {tab.label} {tab.count !== undefined ? tab.count : ""}
        </Link>
      ))}
    </div>
  );
}
