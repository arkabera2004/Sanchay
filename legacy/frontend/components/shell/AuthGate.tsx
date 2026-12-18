"use client";

import { useEffect, type ReactNode } from "react";
import { usePathname, useRouter } from "next/navigation";
import { isLoggedIn } from "@/lib/auth";
import { AppShell } from "./AppShell";

/** Demo-only route gate: redirects to /login when not "logged in" (see
 * lib/auth.ts). /login itself renders without the app chrome (no sidebar). */
export function AuthGate({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const authed = isLoggedIn();

  useEffect(() => {
    if (pathname !== "/login" && !authed) {
      router.replace("/login");
    }
  }, [pathname, authed, router]);

  if (pathname === "/login") {
    return <>{children}</>;
  }

  if (!authed) {
    return null;
  }

  return <AppShell>{children}</AppShell>;
}
