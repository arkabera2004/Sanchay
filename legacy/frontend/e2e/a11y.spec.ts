import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

/**
 * Automated accessibility check per screen (axe-core). Runs against the live
 * dev server with real seeded data, same as smoke.spec.ts. Only fails on
 * "serious"/"critical" violations — "moderate"/"minor" are logged, not failed,
 * since a few are expected on a dark, data-dense dashboard (e.g. color
 * contrast on muted secondary text) and aren't worth blocking the gate over.
 */
const ROUTES = [
  "/",
  "/items",
  "/items/PL-00231/DPO-WAG-01",
  "/exceptions",
  "/forecasts",
  "/policy",
  "/proposals",
  "/runs",
  "/bodham",
  "/settings",
  "/rulebook",
  "/benchmark",
];

for (const route of ROUTES) {
  test(`a11y: ${route}`, async ({ page }) => {
    await page.goto(route);
    await page.waitForLoadState("networkidle");

    const results = await new AxeBuilder({ page }).analyze();
    const blocking = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");

    if (results.violations.length > 0) {
      console.log(
        `${route}: ${results.violations.length} violation(s) — ${results.violations.map((v) => `${v.id} (${v.impact})`).join(", ")}`,
      );
    }

    expect(blocking, JSON.stringify(blocking, null, 2)).toEqual([]);
  });
}
