"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { sanchayProduct } from "@/config/products/sanchay";
import { AppIcon, type IconName } from "@/components/ui/icons";
import { Logo } from "@/components/brand/Logo";
import { SearchBox } from "./SearchBox";
import { Select } from "@/components/ui/Select";
import { formatExtractDate } from "@/lib/format";
import { VIEWERS, type ViewerRole, isViewerRole } from "@/lib/viewerRoles";
import { setViewerRole } from "@/lib/actions";

const VIEWER_OPTIONS = Object.values(VIEWERS).map((v) => ({ value: v.role, label: `${v.label} · ${v.sublabel}` }));

function ViewerSwitcher({ viewerRole }: { viewerRole: ViewerRole }) {
  const viewer = VIEWERS[viewerRole];

  async function handleChange(value: string) {
    if (!isViewerRole(value)) return;
    await setViewerRole(value);
    // router.refresh() re-invalidates the Router Cache, but D3's
    // button audit (and the existing role-switch.spec.ts test, which
    // worked around this the same way) found the current page's own
    // content doesn't reliably pick up the new cookie without a full
    // reload - a hard reload guarantees every server component on the
    // page re-reads the identity cookie it just set.
    window.location.reload();
  }

  return (
    <div className="flex items-center gap-2 pt-2 border-t border-line mt-1">
      <span className="w-6 h-6 rounded-full bg-surface-2 flex items-center justify-center ts-table-header font-semibold shrink-0">
        {viewer.initial}
      </span>
      <Select ariaLabel="Viewing as" value={viewerRole} onChange={handleChange} options={VIEWER_OPTIONS} placeholder={viewer.label} />
    </div>
  );
}

function NavLink({
  label,
  href,
  count,
  icon,
  countTone,
  badge,
}: {
  label: string;
  href: string;
  count?: number;
  icon: IconName;
  countTone?: "amber";
  badge?: string;
}) {
  const pathname = usePathname();
  const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
  return (
    <Link
      href={href}
      aria-current={active ? "page" : undefined}
      className={`flex items-center justify-between px-2 py-[6px] rounded-md ts-body ${
        active ? "bg-action-bg text-action font-medium" : "text-ink hover:bg-surface-2"
      }`}
    >
      <span className="flex items-center gap-2">
        <AppIcon name={icon} className={active ? "text-action w-4" : "text-muted w-4"} />
        <span>{label}</span>
      </span>
      {count !== undefined ? (
        <span className={`ts-small font-semibold ${countTone === "amber" ? "text-amber" : active ? "text-action" : "text-muted font-normal"}`}>
          {count.toLocaleString("en-IN")}
        </span>
      ) : badge ? (
        <span className="ts-small text-muted">{badge}</span>
      ) : null}
    </Link>
  );
}

export function Sidebar({
  counts,
  asOf,
  viewerRole,
}: {
  counts?: Partial<Record<string, number>>;
  asOf: string | null;
  viewerRole: ViewerRole;
}) {
  return (
    <aside
      className="flex flex-col justify-between border-r border-line bg-white h-full shrink-0"
      style={{ width: "var(--sidebar-width)" }}
    >
      <div className="flex flex-col gap-5 px-3 pt-4">
        <div className="px-2">
          <Logo />
        </div>

        <div className="px-2">
          <SearchBox />
        </div>

        <nav className="flex flex-col gap-0.5">
          {sanchayProduct.navTop.map((item) => (
            <NavLink key={item.href} label={item.label} href={item.href} icon={item.icon} countTone={item.countTone} badge={item.badge} count={counts?.[item.countKey ?? ""]} />
          ))}
        </nav>

        {sanchayProduct.navGroups.map((group) => (
          <div key={group.label} className="flex flex-col gap-0.5">
            <span className="px-2 ts-table-header font-semibold uppercase text-muted">
              {group.label}
            </span>
            {group.items.map((item) => (
              <NavLink key={item.href} label={item.label} href={item.href} icon={item.icon} countTone={item.countTone} count={counts?.[item.countKey ?? ""]} />
            ))}
          </div>
        ))}
      </div>

      <div className="flex flex-col gap-2 px-3 py-4 border-t border-line ts-small">
        <div className={`flex items-center gap-1.5 ${asOf ? "text-pass" : "text-muted"}`}>
          <span className={`w-1.5 h-1.5 rounded-full inline-block ${asOf ? "bg-pass" : "bg-muted"}`} />
          <span>{asOf ? "Data is current" : "No data yet"}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-muted">Last extract</span>
          <span className="font-semibold">{formatExtractDate(asOf)}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-muted">Mode</span>
          <span className="font-semibold">Read only</span>
        </div>
        <ViewerSwitcher viewerRole={viewerRole} />
      </div>
    </aside>
  );
}
