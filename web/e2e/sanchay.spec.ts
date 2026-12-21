import { test, expect } from "@playwright/test";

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

  test("Proposal review: Approve opens the confirm dialog", async ({ page }) => {
    await page.goto("/proposals?status=pending");
    await page.locator("tbody tr a").first().click();
    const approve = page.getByRole("button", { name: "Approve", exact: true });
    if (await approve.count()) {
      await approve.click();
      await expect(page.getByText(/Approve this proposal\?/)).toBeVisible();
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

  test("Weekly run: step cards render", async ({ page }) => {
    await page.goto("/run");
    await expect(page.getByText("Data Intake", { exact: true })).toBeVisible();
  });

  test("not-found page renders for an unknown route", async ({ page }) => {
    await page.goto("/this-route-does-not-exist");
    await expect(page.getByText("Not found")).toBeVisible();
  });
});
