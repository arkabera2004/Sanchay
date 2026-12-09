import { SanchayMark } from "@/components/brand/SanchayMark";
import { NAV_ITEMS, UTILITY_NAV_ITEMS } from "@/lib/nav";
import { SidebarItem } from "./SidebarItem";

export function Sidebar() {
  return (
    <aside className="hidden md:flex h-screen w-16 shrink-0 flex-col items-center gap-6 border-r border-muted bg-container py-4">
      <SanchayMark size={28} />
      <nav className="flex flex-1 flex-col items-center gap-2">
        {NAV_ITEMS.map((item) => (
          <SidebarItem key={item.href} {...item} />
        ))}
      </nav>
      <div className="flex flex-col items-center gap-2">
        {UTILITY_NAV_ITEMS.map((item) => (
          <SidebarItem key={item.href} {...item} />
        ))}
      </div>
    </aside>
  );
}
