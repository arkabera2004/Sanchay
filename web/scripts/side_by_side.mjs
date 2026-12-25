import { chromium } from "playwright";
import { readFileSync } from "node:fs";
import path from "node:path";

// Q4: a visual-consistency check - no new npm dependency for image
// composition (no sharp/canvas/jimp), so this builds a plain HTML page
// placing the reference screenshot and each analytics screenshot side
// by side, and uses Playwright (already a dependency) to screenshot
// that page into one comparison image per analytics page.

const REF = path.resolve("../docs/sanchay/reference/compare/08-accuracy-ours.png");
const ANALYTICS_DIR = path.resolve("../docs/sanchay/analytics/screens");
const OUT_DIR = path.resolve("../docs/sanchay/analytics/compare");

const PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"];

function toDataUri(filePath) {
  const buf = readFileSync(filePath);
  return `data:image/png;base64,${buf.toString("base64")}`;
}

const refDataUri = toDataUri(REF);
const browser = await chromium.launch();
const page = await browser.newPage();

for (const slug of PAGES) {
  const ourDataUri = toDataUri(path.join(ANALYTICS_DIR, `${slug}.png`));
  const html = `
    <html><body style="margin:0;background:#eee;font-family:sans-serif;">
      <div style="display:flex;align-items:flex-start;gap:8px;">
        <div style="flex:1;">
          <div style="padding:8px;background:#333;color:#fff;font-size:14px;">Reference: 08 Forecast accuracy</div>
          <img src="${refDataUri}" style="width:100%;display:block;" />
        </div>
        <div style="flex:1;">
          <div style="padding:8px;background:#333;color:#fff;font-size:14px;">Analytics: ${slug}</div>
          <img src="${ourDataUri}" style="width:100%;display:block;" />
        </div>
      </div>
    </body></html>`;
  await page.setContent(html);
  await page.screenshot({ path: `${OUT_DIR}/${slug}-vs-accuracy.png`, fullPage: true });
  console.log(`${slug} comparison -> ${OUT_DIR}/${slug}-vs-accuracy.png`);
}

await browser.close();
