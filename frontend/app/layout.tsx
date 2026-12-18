import type { Metadata } from "next";
import { cookies } from "next/headers";
import { AuthGate } from "@/components/shell/AuthGate";
import { ToastProvider } from "@/components/ui/Toast";
import { parseThemeCookie } from "@/lib/theme";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sanchay · Wayam AI",
  description: "CRIS Procurement Intelligence — demand and inventory intelligence for Indian Railways stores.",
};

export default async function RootLayout({ children }: LayoutProps<"/">) {
  // Theme read server-side from a plain (non-httpOnly) cookie, so the class
  // is correct in the very first HTML response — no injected script, no
  // flash of the wrong theme, no client/server hydration race.
  const cookieStore = await cookies();
  const theme = parseThemeCookie(cookieStore.get("sanchay-theme")?.value);

  return (
    <html lang="en" className={`h-full antialiased font-sans ${theme === "light" ? "light" : ""}`}>
      <body className="h-full">
        <ToastProvider>
          <AuthGate>{children}</AuthGate>
        </ToastProvider>
      </body>
    </html>
  );
}
