import { chromium } from "playwright";

// V1 helper: reads the rendered <StatCard> label/value text off each
// analytics page via Playwright, so analytics_crosscheck.py can compare
// the CSV-independent figure against what the browser actually shows,
// not just the API response.
const BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"];

const browser = await chromium.launch();
const page = await browser.newPage();
const out = {};

for (const slug of PAGES) {
  await page.goto(`${BASE}/analytics/${slug}`, { waitUntil: "networkidle" });
  const cards = await page.$$eval(".card.px-5.py-4", (nodes) =>
    nodes.map((n) => ({
      label: n.querySelector("span")?.textContent?.trim() ?? "",
      value: n.querySelectorAll("span")[1]?.textContent?.trim() ?? "",
      subtext: n.querySelectorAll("span")[2]?.textContent?.trim() ?? null,
    })),
  );
  out[slug] = cards;
}

await browser.close();
console.log(JSON.stringify(out));
