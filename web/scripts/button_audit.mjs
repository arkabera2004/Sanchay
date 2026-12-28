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

async function auditOneControl(browser, route, index, label) {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  const consoleErrors = [];
  const pageErrors = [];
  const badResponses = [];
  let downloadStarted = false;

  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("response", (res) => {
    if (res.status() >= 400) badResponses.push(`${res.status()} ${res.url()}`);
  });
  page.on("download", () => {
    downloadStarted = true;
  });

  let outcome = "nothing happened";
  let ok = false;
  try {
    await page.goto(`${WEB_BASE}${route.path}`, { waitUntil: "load", timeout: 20_000 });
    await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
    if (page.url().includes("/404") || (await page.locator("text=/this page could not be found/i").count()) > 0) {
      await context.close();
      return { label, outcome: "route itself 404s", ok: false };
    }

    const controls = page.locator(CONTROL_SELECTOR);
    let count = await controls.count();
    if (index >= count) {
      // A control count taken right after "networkidle" can still be
      // one short of the eventual, settled DOM (a client component
      // mounting just after its data fetch resolves) - give it one
      // more beat before calling this route genuinely unstable.
      await page.waitForTimeout(1000);
      count = await controls.count();
    }
    if (index >= count) {
      await context.close();
      return { label, outcome: "control no longer present on reload", ok: false };
    }
    const control = controls.nth(index);
    const controlLabel = await describeControl(control).catch(() => label);
    const urlBefore = page.url();
    const textBefore = await page.locator("body").innerText().catch(() => "");
    const dialogBefore = await page.locator("[role='dialog']").count();

    const href = await control.getAttribute("href").catch(() => null);
    const isExternal = href && /^https?:\/\//.test(href) && !href.startsWith(WEB_BASE);
    if (isExternal) {
      await context.close();
      return { label: controlLabel, outcome: `external link (${href}) - not clicked`, ok: true };
    }
    const currentPathAndQuery = urlBefore.slice(WEB_BASE.length) || "/";
    if (href && (href === currentPathAndQuery || href === urlBefore)) {
      await context.close();
      return { label: controlLabel, outcome: "link to the current page - no visible change is correct", ok: true };
    }

    const isDisabled = await control.isDisabled().catch(() => false);
    if (isDisabled) {
      // A control this build has honestly disabled (D3's fix rule #2 -
      // e.g. the Notifications bell, which has no backend to wire to,
      // CONTRACT-GAPS.md) is a correct outcome, not a dead control.
      await context.close();
      return { label: controlLabel, outcome: "intentionally disabled (D3 rule #2)", ok: true };
    }

    const tagName = await control.evaluate((n) => n.tagName.toLowerCase());
    try {
      await control.scrollIntoViewIfNeeded({ timeout: 3000 });
      if (tagName === "select") {
        // A plain .click() only opens/focuses a <select> - it never
        // changes its value, so it can never look like "something
        // happened". Pick whichever non-empty option isn't already
        // selected (an empty '' value is usually a placeholder, not a
        // real, distinct choice).
        const options = await control.locator("option").all();
        const values = await Promise.all(options.map((o) => o.getAttribute("value")));
        const current = await control.inputValue();
        const next = values.find((v) => v && v !== current) ?? values.find((v) => v !== current) ?? values[0];
        if (next != null) await control.selectOption(next);
      } else {
        await control.click({ timeout: 5000, trial: false });
      }
    } catch (err) {
      await context.close();
      return { label: controlLabel, outcome: `click failed: ${err.message.split("\n")[0]}`, ok: false };
    }
    return { label: controlLabel, outcome: "stub - classification + main() land in the next commit", ok: true };
  } catch (err) {
    return { label, outcome: `audit error: ${err.message.split("\n")[0]}`, ok: false };
  }
}
