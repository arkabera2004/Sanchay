import type { Metadata } from "next";
import { Geist, Michroma } from "next/font/google";
import { config } from "@fortawesome/fontawesome-svg-core";
import "@fortawesome/fontawesome-svg-core/styles.css";
import "./command-center.css";

config.autoAddCss = false;

const geist = Geist({
  variable: "--font-cc-geist",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  display: "swap",
});

const michroma = Michroma({
  variable: "--font-cc-michroma",
  subsets: ["latin"],
  weight: "400",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Command Center · Telemetry Dashboard",
  description: "Dark automotive fleet telemetry and incident command center.",
};

export default function CommandCenterLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div
      className={`${geist.variable} ${michroma.variable} cc-theme min-h-screen w-full font-cc-sans`}
    >
      {children}
    </div>
  );
}
