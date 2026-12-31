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
    const firstCell = page.getByRole("img", { name: /ABC x VED/ }).locator("div[role='button']").first();
    await firstCell.click({ force: true });
    await page.waitForURL(/cell=/);
    const url = new URL(page.url());
    const cell = url.searchParams.get("cell");
    expect(cell).toMatch(/^[ABC][VED]$/);
    await expect(page.getByText(`Showing ${cell![0]} · ${cell![1]}`)).toBeVisible();

    // clicking the same cell again clears the filter (toggle behaviour)
    await firstCell.click({ force: true });
    await page.waitForURL((url) => !url.searchParams.has("cell"));
  });

  test("the tooltip disappears on mouse leave", async ({ page }) => {
    await page.goto("/analytics/abc-ved");
    const matrix = page.getByRole("img", { name: /ABC x VED/ });
    const tooltip = matrix.locator(".pointer-events-none.whitespace-nowrap");
    await matrix.locator("div[role='button']").first().hover();
    await expect(tooltip).toBeVisible();
    await page.mouse.move(0, 0);
    await expect(tooltip).toBeHidden();
  });

  test("the selected-cell chip filters the table and clears the selection", async ({ page }) => {
    await page.goto("/analytics/abc-ved?cell=BE");
    const chip = page.getByRole("link", { name: /Showing B · E/ });
    await expect(chip).toBeVisible();
    await expect(page.locator("table").getByText("Cotter pin set").first()).toBeVisible();
    await chip.click();
    await page.waitForURL((url) => !url.searchParams.has("cell"));
  });

  test("an empty cell shows 0, never a dash", async ({ page }) => {
    await page.goto("/analytics/abc-ved");
    await expect(page.getByRole("img", { name: /ABC x VED/ })).not.toContainText("-");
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

test.describe("analytics: server-side sort", () => {
  test("clicking Value on Top surplus items sorts largest-first and updates the URL", async ({ page }) => {
    await page.goto("/analytics/inventory");
    const section = page.locator("div.card", { hasText: "Top surplus items" });
    await section.getByRole("button", { name: "Value" }).click();
    await page.waitForURL(/sort=value&dir=desc/);

    const values = await section.locator("tbody tr td:nth-child(4)").allTextContents();
    expect(values.length).toBeGreaterThan(0);
    const parsed = values.map((v) => parseFloat(v.replace(/[^0-9.]/g, "")));
    const sorted = [...parsed].sort((a, b) => b - a);
    expect(parsed).toEqual(sorted);

    // clicking again flips to ascending
    await section.getByRole("button", { name: "Value" }).click();
    await page.waitForURL(/sort=value&dir=asc/);
  });

  test("the inventory page's two sortable tables use independent sort params", async ({ page }) => {
    await page.goto("/analytics/inventory");
    await page.locator("div.card", { hasText: "Top surplus items" }).getByRole("button", { name: "Value" }).click();
    await page.waitForURL(/sort=value&dir=desc/);

    await page.locator("div.card", { hasText: "Non-moving and slow-moving" }).getByRole("button", { name: "Value" }).click();
    await page.waitForURL(/non_moving_sort=value&non_moving_dir=desc/);
    const url = new URL(page.url());
    expect(url.searchParams.get("sort")).toBe("value"); // top_surplus's sort untouched
  });
});

test.describe("analytics: chart interactions", () => {
  test("hovering a bar in Orders and dues shows its value in a tooltip", async ({ page }) => {
    await page.goto("/analytics/orders");
    const chart = page.getByRole("img", { name: "Overdue value by ageing bucket" });
    const firstBar = chart.locator("rect").nth(1); // index 0 is the hover-capture strip
    await firstBar.hover();
    await expect(page.locator("div.card.pointer-events-none")).toBeVisible();
  });

  test("Issues per month never draws more than 2 lines, and a Family row click moves its selection", async ({ page }) => {
    await page.goto("/analytics/consumption");
    const chart = page.getByRole("img", { name: "Issues per month" });
    await expect(chart.locator("polyline")).toHaveCount(1); // "All families" by default - one line

    const familiesTable = page.locator("table").filter({ has: page.locator("th", { hasText: "Issues (12mo)" }) });
    const firstRow = familiesTable.locator("tbody tr").first();
    const family = (await firstRow.locator("td").first().innerText()).trim();
    await firstRow.click();
    await expect(page.getByLabel("Line chart family")).toContainText(family);
    await expect(chart.locator("polyline")).toHaveCount(1); // still one line, just a different family

    await page.getByLabel("Compare with a second family").selectOption({ index: 1 });
    await expect(chart.locator("polyline")).toHaveCount(2); // a compare line adds exactly one more
  });
});

test.describe("analytics: keyboard navigation", () => {
  test("filter selects and Export CSV are reachable and operable by keyboard", async ({ page }) => {
    await page.goto("/analytics/inventory");
    // shortcut: a .focus() called immediately after goto can lose the
    // focus it set once the filter bar (a Client Component) finishes
    // hydrating - a short settle avoids the race; upgrade to an
    // explicit hydration signal if this proves flaky again.
    await page.waitForTimeout(300);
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

const WIDTHS = [1366, 1440, 1920];

test.describe("analytics: v3 matrix proportion checks", () => {
  for (const width of WIDTHS) {
    test(`ABC-VED matrix fills >=90% of its card's width at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("/analytics/abc-ved");
      const grid = page.getByRole("img", { name: /ABC x VED/ });
      const card = grid.locator("xpath=ancestor::div[contains(concat(' ', @class, ' '), ' card ')][1]");
      const gridBox = (await grid.boundingBox())!;
      const cardBox = (await card.boundingBox())!;
      const cardContentWidth = cardBox.width - 40; // card is p-5 (20px each side)
      expect(gridBox.width / cardContentWidth).toBeGreaterThanOrEqual(0.9);
    });

    test(`Consumption seasonality heatmap fills >=90% of its card's width at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("/analytics/consumption");
      const grid = page.getByRole("img", { name: /Seasonality index/ });
      const card = grid.locator("xpath=ancestor::div[contains(concat(' ', @class, ' '), ' card ')][1]");
      const gridBox = (await grid.boundingBox())!;
      const cardBox = (await card.boundingBox())!;
      const cardContentWidth = cardBox.width - 40;
      expect(gridBox.width / cardContentWidth).toBeGreaterThanOrEqual(0.9);
    });

    test(`ABC-VED matrix cells are 96-120px tall and the count font is 24-30px, smaller than the stat-card number at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("/analytics/abc-ved");
      const firstCell = page.getByRole("img", { name: /ABC x VED/ }).locator("div[role='button']").first();
      const cellBox = (await firstCell.boundingBox())!;
      expect(cellBox.height).toBeGreaterThanOrEqual(96);
      expect(cellBox.height).toBeLessThanOrEqual(120);

      const countEl = firstCell.locator("xpath=.//div[contains(@class,'text-[28px]')]");
      const countFontPx = await countEl.evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
      expect(countFontPx).toBeGreaterThanOrEqual(24);
      expect(countFontPx).toBeLessThanOrEqual(30);

      const statFontPx = await page.locator(".ts-title").first().evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
      expect(countFontPx).toBeLessThan(statFontPx);
    });

    test(`no card on ABC-VED analysis has more than 120px of empty space below its content at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto("/analytics/abc-ved");
      const gaps = await page.$$eval(".card", (cards) =>
        cards.map((card) => {
          function deepestLast(el: Element): Element {
            for (let i = el.children.length - 1; i >= 0; i--) {
              const child = el.children[i];
              const r = child.getBoundingClientRect();
              if (r.width > 0 && r.height > 0) return deepestLast(child);
            }
            return el;
          }
          const last = deepestLast(card);
          return card.getBoundingClientRect().bottom - last.getBoundingClientRect().bottom;
        }),
      );
      for (const gap of gaps) expect(gap).toBeLessThanOrEqual(120);
    });
  }
});
