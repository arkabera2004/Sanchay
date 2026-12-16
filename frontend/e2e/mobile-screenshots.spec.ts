import { test } from "@playwright/test";
import path from "node:path";

/**
 * Mobile screenshots (375px) of every screen, for the Round 3 Phase E
 * screenshot refresh — the desktop set lives in smoke.spec.ts.
 */
const SCREENSHOT_DIR = path.join(__dirname, "..", "..", "docs", "screenshots", "mobile");

const ROUTES = [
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

test.use({ viewport: { width: 375, height: 812 } });

for (const route of ROUTES) {
  test(`${route.name} mobile screenshot`, async ({ page }) => {
    await page.goto(route.path);
    await page.waitForLoadState("networkidle");
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, `${route.name}.png`) });
  });
}
