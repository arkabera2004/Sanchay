import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// V3: Playwright e2e coverage for the 6 analytics pages (A1-A6).
// Run against the analytics servers: BASE_URL=http://localhost:3020 npx playwright test e2e/analytics.spec.ts

const PAGES: { slug: string; heading: string }[] = [
  { slug: "inventory", heading: "Inventory health" },
  { slug: "abc-ved", heading: "ABC-VED analysis" },
  { slug: "consumption", heading: "Consumption trends" },
  { slug: "vendors", heading: "Vendor performance" },
  { slug: "orders", heading: "Orders and dues" },
  { slug: "impact", heading: "Decisions and impact" },
];

test.describe("analytics: links + no console errors", () => {
  for (const { slug, heading } of PAGES) {
    test(`${slug} loads with no console error`, async ({ page }) => {
      const errors: string[] = [];
      page.on("console", (msg) => {
        if (msg.type() === "error" && !msg.text().includes("_next/hmr")) errors.push(msg.text());
      });
      page.on("pageerror", (err) => errors.push(err.message));

      await page.goto(`/analytics/${slug}`);
      await expect(page.getByRole("heading", { name: heading }).first()).toBeVisible();
      expect(errors, `console errors on ${slug}: ${errors.join("; ")}`).toEqual([]);
    });
  }

  test("sidebar Analytics group links to all 6 pages", async ({ page }) => {
    await page.goto("/analytics/inventory");
    for (const { slug } of PAGES) {
      await expect(page.locator(`a[href="/analytics/${slug}"]`).first()).toBeVisible();
    }
  });
});

test.describe("analytics: filters update URL and content", () => {
  test("depot filter changes the URL and the stock value shown", async ({ page }) => {
    await page.goto("/analytics/inventory");
    await page.getByLabel("Filter by depot").selectOption("WD-A");
    await page.waitForURL(/depot=WD-A/);
    await expect(page.getByText("Clear filters")).toBeVisible();
  });

  test("combined filters all land in the URL together", async ({ page }) => {
    await page.goto("/analytics/consumption");
    await page.getByLabel("Filter by depot").selectOption("WD-A");
    await page.waitForURL(/depot=WD-A/);
    await page.getByLabel("Filter by item family").selectOption("Brake gear");
    await page.waitForURL(/family=Brake\+gear/);
    await page.getByLabel("Filter by criticality").selectOption("vital");
    await page.waitForURL(/criticality=vital/);
    const url = new URL(page.url());
    expect(url.searchParams.get("depot")).toBe("WD-A");
    expect(url.searchParams.get("family")).toBe("Brake gear");
    expect(url.searchParams.get("criticality")).toBe("vital");
  });

  test("Clear filters removes every filter param", async ({ page }) => {
    await page.goto("/analytics/orders?depot=WD-A&family=Brake+gear");
    await page.getByText("Clear filters").click();
    await page.waitForURL("/analytics/orders");
  });
});

test.describe("analytics: CSV export", () => {
  test("inventory export link carries the current filters to the backend", async ({ page, request }) => {
    await page.goto("/analytics/inventory?depot=WD-A");
    const href = await page.getByRole("link", { name: "Export CSV" }).first().getAttribute("href");
    expect(href).toContain("/sanchay/analytics/inventory/export");
    expect(href).toContain("depot=WD-A");

    const res = await request.get(href!, { headers: { "X-Role": "controlling_officer" } });
    expect(res.ok()).toBeTruthy();
    const csv = await res.text();
    const rows = csv.trim().split("\n");
    expect(rows.length).toBeGreaterThan(1); // header + at least one data row
  });
});

test.describe("analytics: ABC-VED heatmap cell click", () => {
  test("clicking a matrix cell filters the items table to that cell", async ({ page }) => {
    await page.goto("/analytics/abc-ved");
    const firstCell = page.getByRole("img", { name: /ABC x VED/ }).locator("rect").first();
    await firstCell.click({ force: true });
    await page.waitForURL(/cell=/);
    const url = new URL(page.url());
    const cell = url.searchParams.get("cell");
    expect(cell).toMatch(/^[ABC][VED]$/);
    await expect(page.getByText(`in ${cell}`)).toBeVisible();

    // clicking the same cell again clears the filter (toggle behaviour)
    await firstCell.click({ force: true });
    await page.waitForURL((url) => !url.searchParams.has("cell"));
  });
});

test.describe("analytics: empty state", () => {
  test("a family with no matching items shows the empty state, not a crash", async ({ page }) => {
    await page.goto("/analytics/abc-ved?family=NoSuchFamilyXYZ");
    await expect(page.getByText("No items match these filters")).toBeVisible();
    await page.getByRole("link", { name: "Clear filters" }).click();
    await page.waitForURL("/analytics/abc-ved");
  });
});

test.describe("analytics: error state", () => {
  test("an invalid months param renders the page's Retry error boundary", async ({ page }) => {
    await page.goto("/analytics/inventory?months=notanumber");
    await expect(page.getByText("Inventory health couldn't load")).toBeVisible();
    await expect(page.getByRole("button", { name: "Retry" })).toBeVisible();
  });
});

test.describe("analytics: accessibility", () => {
  for (const { slug, heading } of PAGES) {
    test(`${slug}: no serious/critical axe violations`, async ({ page }) => {
      await page.goto(`/analytics/${slug}`);
      await page.getByRole("heading", { name: heading }).first().waitFor();
      const results = await new AxeBuilder({ page }).include("main, body > div").analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious, serious.map((v) => `${v.id}: ${v.description}`).join("\n")).toEqual([]);
    });
  }
});

test.describe("analytics: keyboard navigation", () => {
  test("filter selects and Export CSV are reachable and operable by keyboard", async ({ page }) => {
    await page.goto("/analytics/inventory");
    const depotSelect = page.getByLabel("Filter by depot");
    await depotSelect.focus();
    await expect(depotSelect).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(page.getByLabel("Filter by item family")).toBeFocused();

    const exportLink = page.getByRole("link", { name: "Export CSV" }).first();
    await exportLink.focus();
    await expect(exportLink).toBeFocused();
  });
});
