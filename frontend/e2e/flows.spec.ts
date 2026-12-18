import { test, expect } from "@playwright/test";

/**
 * End-to-end flow tests, one per key user journey (Round 3 Phase E).
 * Runs against the live dev server with real seeded data — no mocking.
 */

test("approve a pending proposal", async ({ page }) => {
  await page.goto("/proposals");
  const row = page.locator("tbody tr").filter({ has: page.getByRole("button", { name: "Approve" }) }).first();
  await row.getByRole("button", { name: "Approve" }).click();
  await expect(page.getByText(/approved/i).last()).toBeVisible();
});

test("change a pending proposal's qty and land-by date", async ({ page }) => {
  await page.goto("/proposals");
  const row = page.locator("tbody tr").filter({ has: page.getByRole("button", { name: "Change" }) }).first();
  await row.getByRole("button", { name: "Change" }).click();
  await page.getByLabel("Quantity").fill("1234");
  await page.getByLabel("Land by").fill("2027-06-01");
  await page.getByRole("button", { name: "Save change" }).click();
  await expect(page.getByText(/changed/i).last()).toBeVisible();
});

test("reject a pending proposal", async ({ page }) => {
  await page.goto("/proposals");
  const row = page.locator("tbody tr").filter({ has: page.getByRole("button", { name: "Reject" }) }).first();
  await row.getByRole("button", { name: "Reject" }).click();
  await expect(page.getByText(/rejected/i).last()).toBeVisible();
});

test("move an exception through a status transition", async ({ page }) => {
  await page.goto("/exceptions");
  const firstRow = page.locator("tbody tr").first();
  const statusBtn = firstRow.getByRole("button", { name: /open|in progress/i });
  await statusBtn.click();
  await page.getByRole("option", { name: "In progress" }).click();
  await page.waitForTimeout(300);
  await expect(firstRow.getByText("In progress")).toBeVisible();
});

test("trigger a daily run and see it appear in the run list", async ({ page }) => {
  // Daily (A05-A06 only), not weekly — Round 4 R6 made the weekly run's real
  // rolling-origin backtest take minutes, not seconds, and the dev server is
  // single-worker, so a weekly trigger here would block every other test
  // sharing this backend. Daily reuses existing forecasts and stays fast.
  await page.goto("/runs");
  await page.getByRole("button", { name: "Run daily" }).click();
  await expect(page.getByText("Running…")).toBeVisible();
  await expect(page.getByText("Running…")).toBeHidden({ timeout: 15000 });
  await expect(page.locator("text=Daily").first()).toBeVisible();
});

test("ask Bodham and navigate via a record chip", async ({ page }) => {
  await page.goto("/bodham");
  await page.getByRole("button", { name: /What's going on with PL-00231/ }).click();
  const chip = page.getByRole("link", { name: /item #/ }).first();
  await expect(chip).toBeVisible();
  await chip.click();
  await expect(page).toHaveURL(/\/items\/PL-00231\//);
  await expect(page.getByRole("heading", { name: "PL-00231" })).toBeVisible();
});

test("download proposals CSV", async ({ page }) => {
  await page.goto("/proposals");
  const [download] = await Promise.all([page.waitForEvent("download"), page.getByRole("link", { name: /export csv/i }).click()]);
  expect(download.suggestedFilename()).toBe("proposals.csv");
});

test("rule book page lists rules with a status badge and source link", async ({ page }) => {
  await page.goto("/rulebook");
  await expect(page.locator("tbody tr")).not.toHaveCount(0);
  const row = page.locator("tbody tr", { hasText: "transfer_donor_margin" });
  await expect(row.getByText("Assumed")).toBeVisible();
});

test("rule basis chip opens a Drawer with the matched rule's description and status", async ({ page }) => {
  await page.goto("/policy");
  await page.getByRole("button", { name: "Rule basis" }).first().click();
  const drawer = page.getByRole("heading", { name: "Rule basis" });
  await expect(drawer).toBeVisible();
  await expect(page.getByText(/Target service level|Order-up-to buffer/).first()).toBeVisible();
});

test("data-mode banner shows the live mode with a tooltip", async ({ page }) => {
  await page.goto("/");
  const badge = page.getByText("Synthetic demo").first();
  await expect(badge).toBeVisible();
  await badge.hover();
  await expect(page.getByRole("tooltip", { name: /synthetic/i })).toBeVisible();
});

test("item detail 12-month forecast chart shows a model comparison table with a winner", async ({ page }) => {
  await page.goto("/items/PL-00231/DPO-WAG-01");
  await expect(page.getByText("12-month forecast")).toBeVisible();
  await expect(page.getByText("Winner")).toBeVisible();
  await expect(page.locator("tbody tr", { hasText: "ADIDA" })).toBeVisible();
});

test("draft-demand button is disabled when the write-back flag is off", async ({ page }) => {
  await page.goto("/proposals");
  await expect(page.locator("tbody tr").first()).toBeVisible();

  // Approve a pending demand proposal ourselves rather than relying on one
  // already being approved — that's incidental state from other tests/seed
  // runs, not something this test should depend on. Match the Type cell
  // itself (not hasText on the whole row), since every row's Details
  // tooltip reads "...draft demand", which would match any row otherwise.
  const demandTypeCell = page.locator("tbody tr td.capitalize", { hasText: "demand" });
  const pendingDemandRow = demandTypeCell.locator("xpath=ancestor::tr[contains(., 'pending')]").first();
  if ((await pendingDemandRow.count()) === 0) test.skip(true, "no pending demand proposal in this seed to check");
  await pendingDemandRow.getByRole("button", { name: "Approve" }).click();
  await expect(page.getByText(/approved/i).last()).toBeVisible();

  const approvedDemandRow = demandTypeCell.locator("xpath=ancestor::tr[contains(., 'approved')]").first();
  await approvedDemandRow.getByLabel("Details").click();
  await expect(page.getByRole("button", { name: "Draft demand CSV" })).toBeDisabled();
});
