import { chromium } from "playwright";
import path from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_DIR = path.join(REPO_ROOT, "docs", "sanchay", "analytics", "v2", "after");
const WEB_BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";

function cardWithHeading(page, text) {
  return page.locator("div.card", { has: page.locator("h2", { hasText: text }) }).first();
}

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

  // U1: the trend chart and the families table, each as its own card.
  await page.goto(`${WEB_BASE}/analytics/consumption`, { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await page.evaluate(() => window.scrollTo(0, 0));
  await cardWithHeading(page, "Issues per month").screenshot({ path: path.join(OUT_DIR, "u1-trend.png") });
  await cardWithHeading(page, "Families at a glance").screenshot({ path: path.join(OUT_DIR, "u1-table.png") });

  // U3: Line chart tooltip (same page, hover the chart's own svg).
  const lineSvg = cardWithHeading(page, "Issues per month").locator("svg[viewBox='0 0 760 240']");
  await lineSvg.scrollIntoViewIfNeeded();
  const lineBox = await lineSvg.boundingBox();
  if (lineBox) {
    await page.mouse.move(lineBox.x + lineBox.width * 0.6, lineBox.y + lineBox.height * 0.5, { steps: 5 });
  }
  await page.waitForTimeout(300);
  await cardWithHeading(page, "Issues per month").screenshot({ path: path.join(OUT_DIR, "u3-tooltip-line.png") });

  // U3: Heatmap tooltip (seasonality by family, same page).
  const heatCell = cardWithHeading(page, "Seasonality by family").locator("svg g[role='img']").first();
  if (await heatCell.count()) {
    await heatCell.hover();
    await page.waitForTimeout(200);
    await cardWithHeading(page, "Seasonality by family").screenshot({ path: path.join(OUT_DIR, "u3-tooltip-heatmap.png") });
  }

  // U2: filter bar + chips.
  await page.goto(`${WEB_BASE}/analytics/consumption?depot=WD-A&q=brake`, { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await page.locator("div.sticky").first().screenshot({ path: path.join(OUT_DIR, "u2-filterbar.png") });

  // U3: Donut tooltip (Inventory health).
  await page.goto(`${WEB_BASE}/analytics/inventory`, { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  const donutCircle = page.locator("circle[role='img']").first();
  if (await donutCircle.count()) {
    // A donut <circle> is an unfilled ring (fill: none) - its bounding-
    // box center is the hollow middle, not on the stroke, so a plain
    // hover() (or force-hover at the box center) never actually lands
    // on the ring. Move to a point offset from center by the radius.
    const box = await donutCircle.boundingBox();
    const r = Number(await donutCircle.getAttribute("r"));
    if (box) await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2 - r);
    await page.waitForTimeout(200);
    const donutCard = page.locator("div.card", { has: page.locator("svg circle") }).first();
    await donutCard.screenshot({ path: path.join(OUT_DIR, "u3-tooltip-donut.png") });
  }
  // U3: StackedBar tooltip (Stock value by depot, by criticality).
  const stackedRect = cardWithHeading(page, "Stock value by depot, by criticality").locator("rect[role='img']").first();
  if (await stackedRect.count()) {
    await stackedRect.hover();
    await page.waitForTimeout(200);
    await cardWithHeading(page, "Stock value by depot, by criticality").screenshot({ path: path.join(OUT_DIR, "u3-tooltip-stacked.png") });
  }

  // U3: Bar tooltip (Orders and dues' ageing chart).
  await page.goto(`${WEB_BASE}/analytics/orders`, { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  const barG = page.locator("svg g[role='img']").first();
  if (await barG.count()) {
    await barG.hover();
    await page.waitForTimeout(200);
    const barCard = page.locator("div.card", { has: page.locator("svg g[role='img']") }).first();
    await barCard.screenshot({ path: path.join(OUT_DIR, "u3-tooltip-bar.png") });
  }

  // U4: Decisions and impact's weekly card.
  await page.goto(`${WEB_BASE}/analytics/impact`, { waitUntil: "networkidle" });
  await page.waitForTimeout(500);
  await cardWithHeading(page, "Approved, changed, rejected per week").screenshot({ path: path.join(OUT_DIR, "u4-impact.png") });

  await browser.close();
  console.log("done");
}

main();
