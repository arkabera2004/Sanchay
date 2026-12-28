import { chromium } from "playwright";
import path from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const WEB_BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const OUT_DIR = process.argv[2] ?? "before";

const PAGES = [
  { name: "inventory-health", path: "/analytics/inventory" },
  { name: "abc-ved", path: "/analytics/abc-ved" },
  { name: "consumption-trends", path: "/analytics/consumption" },
  { name: "vendor-performance", path: "/analytics/vendors" },
  { name: "orders-and-dues", path: "/analytics/orders" },
  { name: "decisions-and-impact", path: "/analytics/impact" },
];

async function main() {
  const browser = await chromium.launch();
  // AppShell's content lives in a <main overflow-y-auto> sized to the
  // viewport, not the document body - a plain fullPage screenshot only
  // captures what's painted within that inner scroll container, so a
  // page taller than one screen gets silently clipped. Resizing the
  // whole viewport to dodge this instead stretches <main> itself (via
  // flex-1) to the new, oversized height regardless of content, which
  // pushes the sidebar's bottom-pinned footer and the topbar far down
  // the page and makes them reappear in the screenshot. Screenshotting
  // the <main> element directly sidesteps both problems - Playwright
  // captures its full content regardless of the surrounding layout.
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  for (const p of PAGES) {
    await page.goto(`${WEB_BASE}${p.path}`, { waitUntil: "load", timeout: 20_000 });
    await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
    await page.waitForTimeout(500);
    const out = path.join(REPO_ROOT, "docs", "sanchay", "analytics", "v2", OUT_DIR, `${p.name}.png`);
    await page.locator("main").screenshot({ path: out });
    console.log(`captured ${p.name} -> ${out}`);
  }
  await browser.close();
}

main();
