import { test, expect, type Page } from "@playwright/test";
import path from "node:path";

/**
 * Smoke test: every screen loads without a console error, shows real data
 * from the API (not just an empty shell), and gets a screenshot saved to
 * docs/screenshots/. Requires the backend running (seeded + weekly run)
 * and NEXT_PUBLIC_API_URL pointed at it — this is an integration check
 * against real data, not mocked.
 */
const SCREENSHOT_DIR = path.join(__dirname, "..", "..", "docs", "screenshots");

const ROUTES: { path: string; name: string; check: (page: Page) => Promise<void> }[] = [
  {
    path: "/",
    name: "dashboard",
    check: async (page) => {
      // The default Item panel selection is the golden brake-block example.
      await expect(page.getByText("PL-00231").first()).toBeVisible();
      await expect(page.getByText(/Cover Health/)).toBeVisible();
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
    },
  },
  {
    path: "/items",
    name: "items",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
      await expect(page.getByText("PL-00231").first()).toBeVisible();
    },
  },
  {
    path: "/items/PL-00231/DPO-WAG-01",
    name: "item-detail",
    check: async (page) => {
      await expect(page.getByRole("heading", { name: "PL-00231" })).toBeVisible();
      await expect(page.getByText(/Cover runs out in \d+ days/)).toBeVisible();
      await expect(page.getByText("1,837")).toBeVisible(); // on-hand, from the seeded golden example
    },
  },
  {
    path: "/exceptions",
    name: "exceptions",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
      // The live-count chips must reflect a real, non-zero exception queue.
      await expect(page.getByText(/^All\s*\d+/)).toBeVisible();
    },
  },
  {
    path: "/forecasts",
    name: "forecasts",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
    },
  },
  {
    path: "/policy",
    name: "policy",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
      await expect(page.getByText("PL-00231").first()).toBeVisible();
    },
  },
  {
    path: "/proposals",
    name: "proposals",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
    },
  },
  {
    path: "/runs",
    name: "runs",
    check: async (page) => {
      // The node graph for the most recent run, with real row/status data.
      await expect(page.getByText("Agent 01")).toBeVisible();
      await expect(page.getByText(/\d+ in .* \d+ out/).first()).toBeVisible();
    },
  },
  {
    path: "/bodham",
    name: "bodham",
    check: async (page) => {
      await page.getByLabel("Ask Bodham a question").fill("What's going on with PL-00231?");
      await page.getByRole("button", { name: /Ask/ }).click();
      await expect(page.getByText(/PL-00231/).last()).toBeVisible();
      // Linked record refs prove the answer came from real records, not a canned string.
      await expect(page.getByText(/item #\d+/)).toBeVisible();
    },
  },
  {
    path: "/settings",
    name: "settings",
    check: async (page) => {
      await expect(page.getByText("Service levels by criticality")).toBeVisible();
    },
  },
  {
    path: "/rulebook",
    name: "rulebook",
    check: async (page) => {
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
      await expect(page.getByText("transfer_donor_margin")).toBeVisible();
    },
  },
  {
    path: "/benchmark",
    name: "benchmark",
    check: async (page) => {
      await expect(page.getByText(/Series scored: [\d,]+/)).toBeVisible();
      await expect(page.locator("tbody tr")).not.toHaveCount(0);
    },
  },
];

for (const route of ROUTES) {
  test(`${route.name} loads and screenshots`, async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });

    await page.goto(route.path);
    await page.waitForLoadState("networkidle");

    await route.check(page);

    await page.screenshot({ path: path.join(SCREENSHOT_DIR, `${route.name}.png`), fullPage: false });

    expect(consoleErrors, `console errors on ${route.path}`).toEqual([]);
  });
}
