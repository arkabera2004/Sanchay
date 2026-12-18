import type { ReactNode } from "react";
import { Sidebar } from "./Sidebar";
import { MobileTabBar } from "./MobileTabBar";
import { OfficerSelector } from "./OfficerSelector";
import { ThemeToggle } from "./ThemeToggle";
import { LogoutButton } from "./LogoutButton";

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="flex h-screen w-full overflow-hidden bg-page">
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-12 shrink-0 items-center justify-end gap-2 border-b border-muted px-4 md:px-8">
          <OfficerSelector />
          <ThemeToggle />
          <LogoutButton />
        </header>
        <main tabIndex={0} className="flex-1 overflow-y-auto pb-14 md:pb-0 focus:outline-none">{children}</main>
      </div>
      <MobileTabBar />
    </div>
  );
}
