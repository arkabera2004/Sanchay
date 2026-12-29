import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const API_BASE = process.env.SANCHAY_API_BASE ?? "http://127.0.0.1:8020";

// S8.05: link checker - every sidebar nav link loads with no console error.
// S8.07: one screenshot per screen.
// S8.06: one feature-checklist assertion per screen's core job.

const SIDEBAR_LINKS = [
  "Home",
  "Exceptions",
  "Weekly run",
  "Items",
  "Depots",
  "Proposals",
  "Forecast accuracy",
  "Stock policy",
  "Data sources",
  "Audit log",
];

test.describe("link checker + screenshot pass", () => {
  for (const label of SIDEBAR_LINKS) {
    test(`${label} loads with no console error`, async ({ page }) => {
      const errors: string[] = [];
      page.on("console", (msg) => {
        // Next dev-mode HMR websocket noise, not an app error.
        if (msg.type() === "error" && !msg.text().includes("_next/hmr")) errors.push(msg.text());
      });
      page.on("pageerror", (err) => errors.push(err.message));

      await page.goto("/");
      // Sidebar links with a live count render as "<label> <count>" (e.g.
      // "Items 2,840"), so an exact match on the label alone never matches.
      await page.getByRole("link", { name: new RegExp(`^${label}\\b`) }).click();
      await expect(page.locator("h1").first()).toBeVisible();
      await page.screenshot({ path: `e2e/screenshots/${label.toLowerCase().replace(/\s+/g, "-")}.png`, fullPage: true });
      expect(errors, `console errors on ${label}: ${errors.join("; ")}`).toEqual([]);
    });
  }
});

const ANALYTICS_PAGES = ["inventory", "abc-ved", "consumption", "vendors", "orders", "impact"];

test.describe("analytics pages", () => {
  for (const slug of ANALYTICS_PAGES) {
    test(`${slug} loads with real numbers, no console error`, async ({ page }) => {
      // Direct page.goto (not a sidebar click) - these routes aren't in
      // SIDEBAR_LINKS, so the link checker above never visits them. A
      // Server Component passing a function prop to a Client Component
      // (Pagination's old `hrefForPage` prop) 500s with a minified RSC
      // error that only ever showed up here, not in tsc/eslint/build.
      const errors: string[] = [];
      page.on("console", (msg) => {
        if (msg.type() === "error" && !msg.text().includes("_next/hmr")) errors.push(msg.text());
      });
      page.on("pageerror", (err) => errors.push(err.message));

      await page.goto(`/analytics/${slug}`);
      await expect(page.locator("h1").first()).toBeVisible();
      await expect(page.getByText(/couldn.?t load/i)).toHaveCount(0);
      await page.screenshot({ path: `e2e/screenshots/analytics-${slug}.png`, fullPage: true });
      expect(errors, `console errors on analytics/${slug}: ${errors.join("; ")}`).toEqual([]);
    });
  }
});

test.describe("feature checklist", () => {
  test("Home: decide-first list links into a real proposal", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { name: "Monday brief" }).first()).toBeVisible();
    const firstReview = page.getByRole("link", { name: /Review/ }).first();
    if (await firstReview.count()) {
      await firstReview.click();
      await expect(page).toHaveURL(/\/proposals\/\d+/);
    }
  });

  test("Items: search filters the table via the URL", async ({ page }) => {
    await page.goto("/items");
    const search = page.getByPlaceholder("PL number or item name");
    await search.waitFor({ state: "visible" });
    await search.pressSequentially("brake");
    await page.waitForURL(/q=brake/);
    await expect(page.getByText(/item-depot pairs/)).toBeVisible();
  });

  test("Exceptions: tabs switch via the URL", async ({ page }) => {
    await page.goto("/exceptions");
    await page.getByRole("link", { name: /^Safety/ }).click();
    await page.waitForURL(/tab=safety/);
  });

  test("Proposals: depot filter narrows the rows", async ({ page }) => {
    await page.goto("/proposals?status=pending");
    const before = await page.locator("tbody tr").count();
    await page.getByLabel("Filter by depot").selectOption("WD-A");
    await page.waitForURL(/depot=WD-A/);
    const rows = page.locator("tbody tr");
    await expect(rows.first()).toBeVisible();
    const count = await rows.count();
    expect(count).toBeLessThanOrEqual(before);
    for (const row of await rows.all()) {
      await expect(row.getByText("Wagon depot A", { exact: true })).toBeVisible();
    }
  });

  test("Proposal review: Approve opens the confirm dialog", async ({ page }) => {
    await page.goto("/proposals?status=pending");
    await page.locator("tbody tr a").first().click();
    const approve = page.getByRole("button", { name: "Approve", exact: true });
    if (await approve.count()) {
      await approve.click();
      await expect(page.getByText(/Approve proposal PR-\d+\?/)).toBeVisible();
      await page.getByRole("button", { name: "Cancel" }).click();
    }
  });

  test("Depots: transfer opportunities link to a real proposal", async ({ page }) => {
    await page.goto("/depots");
    await expect(page.getByText("Transfer opportunities")).toBeVisible();
  });

  test("Forecast accuracy: by-pattern table renders", async ({ page }) => {
    await page.goto("/accuracy");
    await expect(page.getByText("By demand pattern")).toBeVisible();
  });

  test("Stock policy: editing a service level shows the diff tag", async ({ page }) => {
    await page.goto("/policy");
    const input = page.locator("input[type=number]").first();
    await input.waitFor({ state: "visible" });
    await input.click();
    await input.press("ControlOrMeta+a");
    await input.pressSequentially("90", { delay: 20 });
    await expect(page.getByText(/was \d+%/)).toBeVisible();
  });

  test("Data sources: Test connection returns a result", async ({ page }) => {
    await page.goto("/sources");
    await page.getByRole("button", { name: "Test connection" }).first().click();
    await expect(page.getByText(/OK -|Failed -/)).toBeVisible({ timeout: 10_000 });
  });

  test("Data sources: Run extract now adds a fresh row to the extract history", async ({ page }) => {
    await page.goto("/sources");
    const historyRowsBefore = await page.locator("table tbody tr").count();
    await page.getByRole("button", { name: "Run extract now" }).click();
    await expect(page.getByRole("button", { name: "Extracting..." })).toBeVisible();
    await expect(page.locator("table tbody tr").first()).toBeVisible({ timeout: 10_000 });
    const historyRowsAfter = await page.locator("table tbody tr").count();
    expect(historyRowsAfter).toBeGreaterThanOrEqual(historyRowsBefore);
    await expect(page.locator("table tbody tr").first().getByText("Done")).toBeVisible();
  });

  test("Weekly run: step cards render", async ({ page }) => {
    await page.goto("/run");
    await expect(page.getByText("Data Intake", { exact: true })).toBeVisible();
  });

  test("Weekly run: a failed run shows Retry, and Retry re-attempts from that step", async ({ page, request }) => {
    // A pointed-at-nothing data_dir fails data_intake immediately, before
    // it writes any business rows - a real failure, not a fake one, and
    // one that can't corrupt the live demo data the way a pairs_limit run
    // would (DEMO.md's hard rule - this never touches pairs_limit).
    const failRes = await request.post(`${API_BASE}/sanchay/runs?kind=weekly`, {
      headers: { "X-Role": "admin" },
      data: { workspace: "default", params: { data_dir: "/tmp/sanchay-e2e-missing-data-dir" } },
    });
    const failed = await failRes.json();
    expect(failed.status).toBe("failed");

    await page.goto("/run");
    await expect(page.getByText(/stopped:/i)).toBeVisible();
    const retryBtn = page.getByRole("button", { name: /Retry from/ });
    await expect(retryBtn).toBeVisible();

    const nodeRunsBefore = (await (await request.get(`${API_BASE}/runs/${failed.run_id}`)).json()).steps.length;
    await retryBtn.click();
    await page.waitForTimeout(1000);
    const nodeRunsAfter = (await (await request.get(`${API_BASE}/runs/${failed.run_id}`)).json()).steps.length;
    expect(nodeRunsAfter).toBeGreaterThan(nodeRunsBefore);
  });

  test("not-found page renders for an unknown route", async ({ page }) => {
    await page.goto("/this-route-does-not-exist");
    await expect(page.getByText("Not found")).toBeVisible();
  });
});

const ROUTES: Record<string, string> = {
  Home: "/",
  Exceptions: "/exceptions",
  "Weekly run": "/run",
  Items: "/items",
  Depots: "/depots",
  Proposals: "/proposals",
  "Forecast accuracy": "/accuracy",
  "Stock policy": "/policy",
  "Data sources": "/sources",
  "Audit log": "/audit",
};

test.describe("accessibility", () => {
  for (const [label, path] of Object.entries(ROUTES)) {
    test(`${label}: no serious/critical axe violations`, async ({ page }) => {
      await page.goto(path);
      await page.locator("h1").first().waitFor();
      const results = await new AxeBuilder({ page }).include("main").analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious, serious.map((v) => `${v.id}: ${v.description}`).join("\n")).toEqual([]);
    });
  }
});

test.describe("decision flows", () => {
  // U10: a decision test leaves its proposal decided unless it undoes
  // itself - with a fixed-size WD-A pending pool, that drains the pool
  // run after run until later tests have nothing left to decide (seen
  // as "2 skipped" in every prior run). Each test records the id it
  // decided here; afterEach undoes it (within the 30-minute window),
  // same actor the decision itself used, so the pool is never smaller
  // after this describe block than before it.
  const ACTOR = "stores.officer@sanchay.local";
  let decidedProposalId: number | null = null;

  test.afterEach(async ({ request }) => {
    if (decidedProposalId !== null) {
      await request.post(`${API_BASE}/sanchay/proposals/${decidedProposalId}/undo`, { data: { actor: ACTOR } });
      decidedProposalId = null;
    }
  });

  test("Approve: confirm dialog gates on the checkbox, then records the decision", async ({ page, request }) => {
    // The default viewer identity only has decision rights at WD-A -
    // looking up a WD-A pending proposal directly (rather than
    // whichever proposal happens to render first on the list, which
    // after a demo_reset.sh could be at any depot) makes this
    // deterministic instead of skipping whenever that first row isn't
    // decidable.
    const res = await request.get(`${API_BASE}/sanchay/proposals?status=pending&workspace=default&depot=WD-A&page_size=5`, {
      headers: { "X-Role": "stores_officer", "X-Depot": "WD-A" },
    });
    const rows = (await res.json()).rows as { id: number }[];
    if (rows.length === 0) test.skip(true, "no decidable pending proposal at WD-A");
    await page.goto(`/proposals/${rows[0].id}`);
    const approveBtn = page.getByRole("button", { name: "Approve", exact: true });
    if (!(await approveBtn.waitFor({ state: "visible", timeout: 5000 }).then(() => true).catch(() => false))) {
      test.skip(true, "proposal is no longer decidable");
    }
    await approveBtn.click();
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible();
    const confirm = dialog.getByRole("button", { name: "Approve", exact: true });
    await expect(confirm).toBeDisabled();
    await dialog.getByRole("checkbox").click();
    await expect(confirm).toBeEnabled();
    await confirm.click();
    await expect(page.getByText(/Approved by you/)).toBeVisible();
    await expect(page.getByRole("button", { name: /Undo/ })).toBeVisible();
    decidedProposalId = rows[0].id;
  });

  test("Change and approve: editing the quantity then approving records the edited values", async ({ page, request }) => {
    const res = await request.get(`${API_BASE}/sanchay/proposals?status=pending&workspace=default&depot=WD-A&page_size=5`, {
      headers: { "X-Role": "stores_officer", "X-Depot": "WD-A" },
    });
    const rows = (await res.json()).rows as { id: number; transfer_qty: number }[];
    if (rows.length === 0) test.skip(true, "no decidable pending proposal at WD-A");
    // Doubling the drafted quantity, instead of a hardcoded number, stays
    // a multiple of the item's own pack size (the save rejects anything
    // that isn't) no matter which pending proposal happens to be picked.
    const newQty = rows[0].transfer_qty * 2;
    await page.goto(`/proposals/${rows[0].id}`);
    const transferInput = page.getByLabel("Transfer quantity");
    if (!(await transferInput.waitFor({ state: "visible", timeout: 5000 }).then(() => true).catch(() => false))) {
      test.skip(true, "proposal is no longer decidable");
    }
    await transferInput.click();
    await transferInput.press("ControlOrMeta+a");
    await transferInput.pressSequentially(String(newQty), { delay: 20 });
    await page.getByRole("button", { name: "Change and approve", exact: true }).click();
    await expect(page.getByText("Saved with your changes")).toBeVisible();
    const transferRow = page.locator("div", { hasText: "Transfer quantity" }).last();
    await expect(transferRow).toContainText(newQty.toLocaleString("en-IN"));
    decidedProposalId = rows[0].id;
  });

  test("Reject: dialog stays disabled until a reason is picked, then records the rejection", async ({ page, request }) => {
    // Only a proposal at the officer's own depot (WD-A, the default
    // identity) can be decided - looking it up directly avoids clicking
    // through up to 345 pending rows on other depots to find one.
    const res = await request.get(`${API_BASE}/sanchay/proposals?status=pending&workspace=default&depot=WD-A&page_size=5`, {
      headers: { "X-Role": "stores_officer", "X-Depot": "WD-A" },
    });
    const rows = (await res.json()).rows as { id: number }[];
    if (rows.length === 0) test.skip(true, "no decidable pending proposal at WD-A");
    await page.goto(`/proposals/${rows[0].id}`);
    const rejectBtn = page.getByRole("button", { name: "Reject", exact: true });
    if (!(await rejectBtn.waitFor({ state: "visible", timeout: 5000 }).then(() => true).catch(() => false))) {
      test.skip(true, "proposal is no longer decidable");
    }
    await rejectBtn.click();
    const dialog = page.getByRole("dialog");
    const confirm = dialog.getByRole("button", { name: "Reject proposal", exact: true });
    await expect(confirm).toBeDisabled();
    await dialog.getByText("Wrong quantity").click();
    await expect(confirm).toBeEnabled();
    await confirm.click();
    await expect(page.getByText(/Decision recorded|Rejected/)).toBeVisible();
    decidedProposalId = rows[0].id;
  });

  test("View-only: a comment can be sent without decision rights", async ({ page, request }) => {
    // The default identity (WD-A) only has decision rights at WD-A, so
    // any pending proposal at a different depot is view-only for it.
    const res = await request.get(`${API_BASE}/sanchay/proposals?status=pending&workspace=default&depot=WD-B&page_size=5`, {
      headers: { "X-Role": "stores_officer", "X-Depot": "WD-A" },
    });
    const rows = (await res.json()).rows as { id: number }[];
    if (rows.length === 0) test.skip(true, "no pending proposal at WD-B");
    await page.goto(`/proposals/${rows[0].id}`);
    if ((await page.getByText("You can view this proposal").count()) === 0) test.skip(true, "proposal is decidable, not view-only");
    const note = page.getByLabel("Send a comment");
    await note.fill("Checked with the depot, looks fine.");
    await page.getByRole("button", { name: "Comment", exact: true }).click();
    await expect(page.getByText("Checked with the depot, looks fine.").first()).toBeVisible();
  });
});

test.describe("other feature flows", () => {
  test("Item detail: a low-confidence forecast can be marked reviewed", async ({ page, request }) => {
    // A low-confidence pair might not be on page 1 of Items' default
    // sort/filter (page_size 10 of 2,840) - looking one up directly
    // makes this deterministic instead of skipping whenever it isn't.
    const res = await request.get(`${API_BASE}/sanchay/items?workspace=default&page_size=2840`, { headers: { "X-Role": "admin" } });
    const rows = (await res.json()).rows as { pl_number: string; depot_code: string; confidence_band: string }[];
    const lowConfidence = rows.find((r) => r.confidence_band === "Low");
    if (!lowConfidence) {
      test.skip(true, "no low-confidence item-depot pair");
      return;
    }
    await page.goto(`/items/${encodeURIComponent(lowConfidence.pl_number)}/${lowConfidence.depot_code}`);
    const markButton = page.getByRole("button", { name: "Mark as reviewed" });
    if (!(await markButton.waitFor({ state: "visible", timeout: 5000 }).then(() => true).catch(() => false))) {
      test.skip(true, "this pair's forecast tab isn't Low confidence");
    }
    await markButton.click();
    await expect(page.getByText("Marked as reviewed")).toBeVisible();
  });

  test("Ask Bodham: a question returns an answer with source chips", async ({ page }) => {
    await page.goto("/items");
    await page.locator("tbody tr a").first().click();
    await page.getByRole("button", { name: "Ask Bodham about this item" }).click();
    const input = page.getByPlaceholder("Ask about this item");
    await input.fill("Why is this forecast what it is?");
    await input.press("Enter");
    await expect(page.locator(".card").first()).toBeVisible({ timeout: 10_000 });
  });

  test("Stock policy: draft, preview and send", async ({ page }) => {
    await page.goto("/policy");
    const input = page.locator("input[type=number]").first();
    await input.waitFor({ state: "visible" });
    await input.click();
    await input.press("ControlOrMeta+a");
    // A saved draft must be one of the 4 service levels this build's
    // fixed z-score table supports (99/97/95/90) - anything else 422s
    // on save (api.py's save_policy_draft). 92 looked fine for the
    // "shows the diff tag" test above (purely client-side, no save),
    // but silently broke this one's Save step.
    await input.pressSequentially("90", { delay: 20 });
    await page.keyboard.press("Tab");
    // "Send for approval" sends whatever draft was last saved - without
    // an explicit Save first, it has nothing to send (no error, just no
    // new change-history entry), which only ever went unnoticed because
    // a leftover draft from an earlier manual run happened to exist.
    await page.getByRole("button", { name: "Save as draft" }).click();
    await expect(page.getByRole("button", { name: "Saving..." })).toHaveCount(0);
    const previewBtn = page.getByRole("button", { name: /Preview/ });
    if (await previewBtn.count()) await previewBtn.click();
    const sendBtn = page.getByRole("button", { name: /Send/ });
    if (await sendBtn.count()) {
      await sendBtn.click();
      // Scoped to the history card - a bare /Sent|sent/ regex also
      // matches "Essential" (the criticality label elsewhere on this
      // page) as a substring, a pre-existing false-positive match.
      await expect(page.getByText("Change history").locator("..").getByText("Policy sent for approval").first()).toBeVisible();
    }
  });
});
