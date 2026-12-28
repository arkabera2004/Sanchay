import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_PATH = path.join(REPO_ROOT, "docs", "sanchay", "demo", "TEXT-SCAN.md");
const WEB_BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const API_BASE = process.env.SANCHAY_API_BASE ?? "http://127.0.0.1:8020";

// D6: no forbidden string may appear in any page's rendered text.
const FORBIDDEN = [
  /\bWayam\b/, /\bsynthetic\b/i, /\bdemo\b/i, /\bsample\b/i, /\bmock\b/i, /\blorem\b/i,
  /\bTODO\b/, /\bundefined\b/, /\bnull\b/, /\bNaN\b/, /\bInfinity\b/, /-0\b/, /\[object/,
  /\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/, // raw ISO timestamp
  /\bWD-[A-Z]\|/, // a raw depot code used as a literal separator/key (not a display label)
  /[–—]/, // en dash / em dash
];

async function resolveFixtures() {
  const proposals = await fetch(`${API_BASE}/sanchay/proposals?workspace=default&status=pending&depot=WD-A&page_size=1`, { headers: { "X-Role": "admin" } }).then((r) => r.json());
  return { heroProposalId: proposals.rows?.[0]?.id ?? 4 };
}

function routes(fixtures) {
  return [
    { name: "Home", path: "/" },
    { name: "Exceptions", path: "/exceptions" },
    { name: "Items", path: "/items" },
    { name: "Item detail (hero)", path: "/items/3010%202217/WD-A" },
    { name: `Proposal ${fixtures.heroProposalId}`, path: `/proposals/${fixtures.heroProposalId}` },
    { name: "Depots", path: "/depots" },
    { name: "Weekly run", path: "/run" },
    { name: "Forecast accuracy", path: "/accuracy" },
    { name: "Stock policy", path: "/policy" },
    { name: "Data sources", path: "/sources" },
    { name: "Proposals list", path: "/proposals" },
    { name: "Audit log", path: "/audit" },
    { name: "Analytics: Inventory health", path: "/analytics/inventory" },
    { name: "Analytics: ABC-VED", path: "/analytics/abc-ved" },
    { name: "Analytics: Consumption trends", path: "/analytics/consumption" },
    { name: "Analytics: Vendor performance", path: "/analytics/vendors" },
    { name: "Analytics: Orders and dues", path: "/analytics/orders" },
    { name: "Analytics: Decisions and impact", path: "/analytics/impact" },
  ];
}

async function main() {
  const fixtures = await resolveFixtures();
  const browser = await chromium.launch();
  const rows = [];

  for (const route of routes(fixtures)) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    const consoleErrors = [];
    page.on("console", (msg) => {
      if (msg.type() === "error" && !msg.text().includes("_next/hmr")) consoleErrors.push(msg.text());
    });
    try {
      await page.goto(`${WEB_BASE}${route.path}`, { waitUntil: "load", timeout: 20_000 });
      await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
      const title = await page.title();
      const favicon = await page.locator("link[rel*='icon']").count();
      const text = await page.locator("body").innerText();
      const hits = [];
      for (const re of FORBIDDEN) {
        const m = text.match(re);
        if (m) hits.push(`${re}: "${m[0]}"`);
      }
      rows.push({
        page: route.name,
        title,
        favicon: favicon > 0 ? "present" : "MISSING",
        consoleErrors: consoleErrors.length ? consoleErrors.join(" | ") : "none",
        forbidden: hits.length ? hits.join("; ") : "none",
        ok: hits.length === 0 && favicon > 0 && consoleErrors.length === 0,
      });
    } catch (err) {
      rows.push({ page: route.name, title: "(load failed)", favicon: "?", consoleErrors: err.message, forbidden: "n/a", ok: false });
    }
    await page.close();
  }
  await browser.close();

  const failing = rows.filter((r) => !r.ok);
  const lines = [
    "# D6: text scan, console, titles, favicon",
    "",
    `${rows.length} routes scanned at 1440x900. ${failing.length} failing.`,
    "",
    "| page | title | favicon | console errors | forbidden strings | ok |",
    "|---|---|---|---|---|---|",
    ...rows.map((r) => `| ${r.page} | ${r.title} | ${r.favicon} | ${r.consoleErrors.replace(/\|/g, "\\|")} | ${r.forbidden.replace(/\|/g, "\\|")} | ${r.ok} |`),
  ];
  fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });
  fs.writeFileSync(OUT_PATH, lines.join("\n") + "\n");
  console.log(`wrote ${OUT_PATH} - ${rows.length} rows, ${failing.length} failing`);
  process.exit(failing.length ? 1 : 0);
}

main();
