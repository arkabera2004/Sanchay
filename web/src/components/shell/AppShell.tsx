import { Sidebar } from "./Sidebar";
import { Breadcrumb } from "./Breadcrumb";
import { RunNowButton } from "@/components/sanchay/RunNowButton";
import { getSnapshot } from "@/lib/api";
import { AppIcon } from "@/components/ui/icons";
import { IconButton } from "@/components/ui/IconButton";

export async function AppShell({
  children,
  counts,
  title,
}: {
  children: React.ReactNode;
  counts?: Partial<Record<string, number>>;
  title?: string;
}) {
  const snapshot = await getSnapshot();
  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <Sidebar counts={counts} asOf={snapshot.as_of} />
      <div className="flex flex-col flex-1 min-w-0">
        <header
          className="flex items-center justify-between border-b border-line bg-white px-6 shrink-0"
          style={{ height: "var(--topbar-height)" }}
        >
          <div className="flex items-center gap-2 ts-body">
            <Breadcrumb />
          </div>
          <div className="flex items-center gap-2">
            <IconButton icon="bell" label="Notifications" />
            <button className="btn-secondary inline-flex items-center gap-1.5">
              <AppIcon name="ask-bodham" />
              Ask Bodham
            </button>
            <RunNowButton />
          </div>
        </header>
        <main className="flex-1 overflow-y-auto px-8 py-7">
          {title ? <h1 className="ts-title mb-1">{title}</h1> : null}
          {children}
        </main>
      </div>
    </div>
  );
}
