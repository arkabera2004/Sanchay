import { test, expect } from "@playwright/test";
import path from "node:path";

/**
 * Smoke test: every screen loads without a console error, and gets a
 * screenshot saved to docs/screenshots/. Requires the backend running
 * (seeded + weekly run) and NEXT_PUBLIC_API_URL pointed at it — this is
 * an integration check against real data, not mocked.
 */
const SCREENSHOT_DIR = path.join(__dirname, "..", "..", "docs", "screenshots");

const ROUTES: { path: string; name: string }[] = [
  { path: "/", name: "dashboard" },
  { path: "/items", name: "items" },
  { path: "/items/PL-00231/DPO-WAG-01", name: "item-detail" },
  { path: "/exceptions", name: "exceptions" },
  { path: "/forecasts", name: "forecasts" },
  { path: "/policy", name: "policy" },
  { path: "/proposals", name: "proposals" },
  { path: "/runs", name: "runs" },
  { path: "/bodham", name: "bodham" },
  { path: "/settings", name: "settings" },
];

for (const route of ROUTES) {
  test(`${route.name} loads and screenshots`, async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });

    await page.goto(route.path);
    await page.waitForLoadState("networkidle");
    await expect(page.locator("body")).toBeVisible();

    await page.screenshot({ path: path.join(SCREENSHOT_DIR, `${route.name}.png`), fullPage: false });

    expect(consoleErrors, `console errors on ${route.path}`).toEqual([]);
  });
}
