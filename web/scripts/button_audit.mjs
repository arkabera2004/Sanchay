import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_PATH = path.join(REPO_ROOT, "docs", "sanchay", "demo", "BUTTON-AUDIT.md");

// D3: every control on every page must do something real. For each
// route, lists every button/a[href]/select/tab/checkbox/radio and
// clicks each one in a FRESH page (so one click's side effects can't
// contaminate the next), recording what happened. Writes
// docs/sanchay/demo/BUTTON-AUDIT.md.

const WEB_BASE = process.env.SANCHAY_WEB_BASE ?? "http://localhost:3020";
const API_BASE = process.env.SANCHAY_API_BASE ?? "http://127.0.0.1:8020";
const CONTROL_SELECTOR = "button, a[href], select, [role='tab'], input[type='checkbox'], input[type='radio']";
const SETTLE_MS = 1200;

async function resolveFixtures() {
  const proposals = await fetch(`${API_BASE}/sanchay/proposals?workspace=default&status=pending&depot=WD-A&page_size=1`, { headers: { "X-Role": "admin" } }).then((r) => r.json());
  const heroProposalId = proposals.rows?.[0]?.id ?? null;
  return { heroProposalId };
}

function routes(fixtures) {
  const list = [
    { name: "Home", path: "/" },
    { name: "Exceptions", path: "/exceptions" },
    { name: "Items", path: "/items" },
    { name: "Item detail (hero)", path: "/items/3010%202217/WD-A" },
    { name: `Proposal PR-${String(fixtures.heroProposalId ?? 0).padStart(4, "0")}`, path: fixtures.heroProposalId ? `/proposals/${fixtures.heroProposalId}` : "/proposals/1" },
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
  for (let i = 1; i <= 13; i++) {
    const s = `s${String(i).padStart(2, "0")}`;
    list.push({ name: `State ${s.toUpperCase()}`, path: `/?state=${s}` });
  }
  return list;
}

async function describeControl(el) {
  return el.evaluate((node) => {
    const tag = node.tagName.toLowerCase();
    const label = (node.getAttribute("aria-label") || node.innerText || node.getAttribute("title") || node.getAttribute("href") || "").trim().slice(0, 60).replace(/\s+/g, " ");
    return `${tag}${node.getAttribute("role") ? `[role=${node.getAttribute("role")}]` : ""}: ${label || "(no label)"}`;
  });
}

