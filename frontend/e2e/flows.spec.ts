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

test("trigger a weekly run and see it appear in the run list", async ({ page }) => {
  await page.goto("/runs");
  await page.getByRole("button", { name: "Run weekly" }).click();
  await expect(page.getByText("Running…")).toBeVisible();
  await expect(page.getByText("Running…")).toBeHidden({ timeout: 15000 });
  await expect(page.locator("text=Weekly").first()).toBeVisible();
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
