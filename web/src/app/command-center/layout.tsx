import type { Metadata } from "next";
import "./command-center.css";

export const metadata: Metadata = {
  title: "Command Center · Telemetry Dashboard",
  description: "Dark automotive fleet telemetry and incident command center.",
};

export default function CommandCenterLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <div className="cc-theme min-h-screen w-full">{children}</div>;
}
