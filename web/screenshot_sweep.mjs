import { chromium } from "playwright";

const BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3010";
const OUT = "../docs/sanchay/reference/compare";
const ANALYTICS_OUT = "../docs/sanchay/analytics/screens";

// Q2: the 6 analytics pages, captured the same way as every other
// screen here (1440x900 viewport, full page) - real PNGs via
// page.screenshot(), not a renamed JPEG.
const ANALYTICS_SCREENS = [
  ["inventory", "/analytics/inventory"],
  ["abc-ved", "/analytics/abc-ved"],
  ["consumption", "/analytics/consumption"],
  ["vendors", "/analytics/vendors"],
  ["orders", "/analytics/orders"],
  ["impact", "/analytics/impact"],
];

const SCREENS = [
  ["00-shell", "/"],
  ["01-home", "/"],
  ["02-exceptions", "/exceptions"],
  ["03-items", "/items"],
  ["04-item-detail", "/items/3010%202217/WD-A"],
  ["05-proposal-review", "/proposals/4"],
  ["06-depots", "/depots"],
  ["07-weekly-run", "/run"],
  ["08-accuracy", "/accuracy"],
  ["09-policy", "/policy"],
  ["10-sources", "/sources"],
  ["proposals-list", "/proposals"],
  ["audit-log", "/audit"],
];

const STATES = [
  ["s01", "/?state=s01"],
  ["s02", "/?state=s02"],
  ["s03", "/?state=s03"],
  ["s04", "/items?state=s04"],
  ["s05", "/?state=s05"],
  ["s06", "/items/3010%202217/WD-A?state=s06"],
  ["s07", "/items/3010%202217/WD-A?state=s07"],
  ["s09", "/proposals/4?state=s09"],
  ["s10", "/proposals/4?state=s10"],
  ["s11", "/proposals/4?state=s11"],
  ["s12", "/proposals/4?state=s12"],
  ["s13", "/run?state=s13"],
];

// ANALYTICS_ONLY=1 captures just the 6 analytics pages (e.g. when
// running against a copy whose port/dataset doesn't match the main
// reference sweep's own fixtures) without touching the other
// screenshots below.
const analyticsOnly = process.env.ANALYTICS_ONLY === "1";

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

if (!analyticsOnly) {
  for (const [slug, path] of SCREENS) {
    await page.goto(`${BASE}${path}`, { waitUntil: "networkidle" });
    await page.screenshot({ path: `${OUT}/${slug}-ours.png`, fullPage: true });
    console.log(`${slug} -> ${path} captured`);
  }

  for (const [slug, path] of STATES) {
    await page.goto(`${BASE}${path}`, { waitUntil: "networkidle" });
    await page.screenshot({ path: `${OUT}/state-${slug}-ours.png`, fullPage: true });
    console.log(`state-${slug} -> ${path} captured`);
  }
}

for (const [slug, path] of ANALYTICS_SCREENS) {
  await page.goto(`${BASE}${path}`, { waitUntil: "networkidle" });
  await page.screenshot({ path: `${ANALYTICS_OUT}/${slug}.png`, fullPage: true });
  console.log(`analytics ${slug} -> ${path} captured`);
}

if (!analyticsOnly) {
  // S08 (Ask Bodham) is interactive, not a page state.
  await page.goto(`${BASE}/items/3010%202217/WD-A`, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: "Ask Bodham about this item" }).click();
  await page.getByPlaceholder("Ask about this item").fill("Why is this forecast what it is?");
  await page.getByPlaceholder("Ask about this item").press("Enter");
  await page.waitForTimeout(500);
  await page.screenshot({ path: `${OUT}/state-s08-ours.png`, fullPage: true });
  console.log("state-s08 captured");
}

await browser.close();
