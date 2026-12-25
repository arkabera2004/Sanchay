import { chromium } from "playwright";

// V5: each analytics page's first load must be under 2s on `next start`.
const BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"];

const browser = await chromium.launch();
const results = [];
let anyFail = false;

for (const slug of PAGES) {
  const page = await browser.newPage();
  const start = Date.now();
  await page.goto(`${BASE}/analytics/${slug}`, { waitUntil: "load" });
  const ms = Date.now() - start;
  results.push({ slug, ms });
  console.log(`${slug}: ${ms}ms`);
  if (ms >= 2000) anyFail = true;
  await page.close();
}

await browser.close();

if (anyFail) {
  console.error("\nFAILURES: some pages took >= 2000ms");
  process.exit(1);
}
console.log("\nAll pages load under 2s.");
