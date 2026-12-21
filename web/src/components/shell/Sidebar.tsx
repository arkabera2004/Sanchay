import Link from "next/link";
import { sanchayProduct } from "@/config/products/sanchay";

function NavLink({ label, href, count }: { label: string; href: string; count?: number }) {
  return (
    <Link
      href={href}
      className="flex items-center justify-between px-2 py-[6px] rounded-md text-[13px] text-ink hover:bg-surface-2"
    >
      <span>{label}</span>
      {count !== undefined ? <span className="text-[12px] text-muted">{count}</span> : null}
    </Link>
  );
}

export function Sidebar({ counts, asOf }: { counts?: Partial<Record<string, number>>; asOf: string | null }) {
  return (
    <aside
      className="flex flex-col justify-between border-r border-line bg-white h-full shrink-0"
      style={{ width: "var(--sidebar-width)" }}
    >
      <div className="flex flex-col gap-5 px-3 pt-4">
        <div className="flex items-center justify-between px-2">
          <span className="font-semibold text-[15px] tracking-[-0.01em]">{sanchayProduct.name}</span>
          <span className="text-[11px] text-muted">Stores</span>
        </div>

        <nav className="flex flex-col gap-0.5">
          {sanchayProduct.navTop.map((item) => (
            <NavLink key={item.href} label={item.label} href={item.href} count={counts?.[item.countKey ?? ""]} />
          ))}
        </nav>

        {sanchayProduct.navGroups.map((group) => (
          <div key={group.label} className="flex flex-col gap-0.5">
            <span className="px-2 text-[11px] font-semibold uppercase tracking-[0.04em] text-muted">
              {group.label}
            </span>
            {group.items.map((item) => (
              <NavLink key={item.href} label={item.label} href={item.href} count={counts?.[item.countKey ?? ""]} />
            ))}
          </div>
        ))}
      </div>

      <div className="flex flex-col gap-2 px-3 py-4 border-t border-line text-[12px]">
        <div className={`flex items-center gap-1.5 ${asOf ? "text-pass" : "text-muted"}`}>
          <span className={`w-1.5 h-1.5 rounded-full inline-block ${asOf ? "bg-pass" : "bg-muted"}`} />
          <span>{asOf ? "Data is current" : "No data yet"}</span>
        </div>
        <div className="text-muted">Last extract: {asOf ?? "Never"}</div>
        <div className="text-muted">Mode: Read only</div>
        <div className="flex items-center gap-2 pt-2 border-t border-line mt-1">
          <span className="w-6 h-6 rounded-full bg-surface-2 flex items-center justify-center text-[11px] font-semibold">
            S
          </span>
          <div className="flex flex-col leading-tight">
            <span className="font-medium">Stores Officer</span>
            <span className="text-muted">Wagon depot stores</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
