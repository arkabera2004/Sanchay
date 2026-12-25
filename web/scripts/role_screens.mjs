import { chromium } from "playwright";

// T5: real 1440x900 PNGs of Inventory health for both viewer roles
// (the new "Viewing as" switcher - Sidebar.tsx / lib/identity.ts),
// same convention as screenshot_sweep.mjs's ANALYTICS_SCREENS.
const BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const OUT = "../docs/sanchay/analytics/screens";

const ROLES = [
  ["inventory-stores-officer", "stores_officer"],
  ["inventory-controlling-officer", "controlling_officer"],
];

const browser = await chromium.launch();
for (const [slug, role] of ROLES) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addCookies([{ name: "sanchay_viewer_role", value: role, url: BASE }]);
  const page = await ctx.newPage();
  await page.goto(`${BASE}/analytics/inventory`, { waitUntil: "networkidle" });
  await page.screenshot({ path: `${OUT}/${slug}.png`, fullPage: true });
  console.log(`${slug} captured`);
  await ctx.close();
}
await browser.close();
