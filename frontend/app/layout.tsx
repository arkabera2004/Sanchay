import type { Metadata } from "next";
import { AppShell } from "@/components/shell/AppShell";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sanchay",
  description: "CRIS Procurement Intelligence — demand and inventory intelligence for Indian Railways stores.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased font-sans">
      <body className="h-full">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
