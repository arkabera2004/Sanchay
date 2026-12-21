import { Sidebar } from "./Sidebar";
import { SearchBox } from "./SearchBox";
import { RunNowButton } from "@/components/sanchay/RunNowButton";
import { getSnapshot } from "@/lib/api";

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
          <div className="flex items-center gap-2 text-[13px]">
            <SearchBox />
          </div>
          <div className="flex items-center gap-2">
            <button className="btn-secondary">Ask Bodham</button>
            <RunNowButton />
          </div>
        </header>
        <main className="flex-1 overflow-y-auto px-8 py-7">
          {title ? <h1 className="text-[30px] leading-[34px] font-semibold tracking-[-0.02em] mb-1">{title}</h1> : null}
          {children}
        </main>
      </div>
    </div>
  );
}
