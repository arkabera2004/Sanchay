import Link from "next/link";
import { Sidebar } from "./Sidebar";
import { Breadcrumb } from "./Breadcrumb";
import { RunNowButton } from "@/components/sanchay/RunNowButton";
import { getSnapshot, getHome } from "@/lib/api";
import { getViewerRole } from "@/lib/identity";
import { AppIcon } from "@/components/ui/icons";
import { IconButton } from "@/components/ui/IconButton";

export async function AppShell({
  children,
  title,
  breadcrumb,
}: {
  children: React.ReactNode;
  title?: string;
  breadcrumb?: React.ReactNode;
}) {
  const [snapshot, home, viewerRole] = await Promise.all([getSnapshot(), getHome(), getViewerRole()]);
  const counts = {
    items_at_risk: home.items_at_risk,
    items_checked: home.items_checked,
    depots_checked: home.depots_checked,
    proposals_waiting: home.proposals_waiting,
  };
  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <Sidebar counts={counts} asOf={snapshot.as_of} viewerRole={viewerRole} />
      <div className="flex flex-col flex-1 min-w-0">
        <header
          className="flex items-center justify-between border-b border-line bg-white px-6 shrink-0"
          style={{ height: "var(--topbar-height)" }}
        >
          <div className="flex items-center gap-2 ts-body">
            {breadcrumb ?? <Breadcrumb />}
          </div>
          <div className="flex items-center gap-2">
            <IconButton icon="bell" label="Notifications" disabledReason="Not available in this phase" />
            <Link
              href="/items"
              title="Ask Bodham answers questions about one item - pick an item first"
              className="btn-secondary inline-flex items-center gap-1.5"
            >
              <AppIcon name="ask-bodham" />
              Ask Bodham
            </Link>
            <RunNowButton />
          </div>
        </header>
        <main className="flex-1 overflow-y-auto px-8 py-7" tabIndex={0} aria-label="Main content">
          {title ? <h1 className="ts-title mb-1">{title}</h1> : null}
          {children}
        </main>
      </div>
    </div>
  );
}
