import type { ReactNode } from "react";
import { Sidebar } from "./Sidebar";
import { MobileTabBar } from "./MobileTabBar";

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="flex h-screen w-full overflow-hidden bg-page">
      <Sidebar />
      <main className="flex-1 overflow-y-auto pb-14 md:pb-0">{children}</main>
      <MobileTabBar />
    </div>
  );
}
