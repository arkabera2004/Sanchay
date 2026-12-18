import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

/**
 * Demo login gate + theme toggle (see lib/auth.ts, lib/theme.ts). Runs
 * against a fresh, unauthenticated context — every other spec in this suite
 * uses the pre-authenticated storage state from global-setup.ts instead.
 */
test.use({ storageState: { cookies: [], origins: [] } });

test("a11y: /login", async ({ page }) => {
  await page.goto("/login");
  await page.waitForLoadState("networkidle");
  const results = await new AxeBuilder({ page }).analyze();
  const blocking = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(blocking, JSON.stringify(blocking, null, 2)).toEqual([]);
});

test("unauthenticated visit redirects to /login", async ({ page }) => {
  await page.goto("/");
  await page.waitForURL(/\/login/);
  await expect(page.getByRole("heading", { name: "Sanchay" })).toBeVisible();
});

test("any non-empty email/password logs in and reaches the dashboard", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("random@nowhere.test");
  await page.getByLabel("Password").fill("whatever123");
  await page.getByRole("button", { name: "Log in" }).click();
  await page.waitForURL("/");
  await expect(page.getByText("PL-00231").first()).toBeVisible();
});

test("empty fields show an error instead of logging in", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByText(/Enter an email and password/)).toBeVisible();
  await expect(page).toHaveURL(/\/login/);
});

test("theme toggle switches to light mode and persists across a reload", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("a@b.com");
  await page.getByLabel("Password").fill("x");
  await page.getByRole("button", { name: "Log in" }).click();
  await page.waitForURL("/");

  await page.getByRole("button", { name: "Switch to light mode" }).click();
  await expect(page.locator("html")).toHaveClass(/light/);

  await page.reload();
  await expect(page.locator("html")).toHaveClass(/light/);

  // Back to dark, for any test that runs after this one in the same context.
  await page.getByRole("button", { name: "Switch to dark mode" }).click();
});

test("log out returns to the login page", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("a@b.com");
  await page.getByLabel("Password").fill("x");
  await page.getByRole("button", { name: "Log in" }).click();
  await page.waitForURL("/");

  await page.getByRole("button", { name: "Log out" }).click();
  await page.waitForURL(/\/login/);

  // Logging out really cleared the session — a fresh visit to a protected
  // route redirects back to /login rather than showing stale content.
  await page.goto("/settings");
  await page.waitForURL(/\/login/);
});
