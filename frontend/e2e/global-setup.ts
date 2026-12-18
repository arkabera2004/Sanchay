import { chromium } from "@playwright/test";

/**
 * Pre-authenticates one storage state shared by every spec: the demo login
 * gate (AuthGate, see lib/auth.ts) would otherwise redirect every
 * `page.goto()` in the suite to /login. login.spec.ts tests the gate itself
 * against a separate, unauthenticated context.
 */
export default async function globalSetup() {
  const baseURL = process.env.PLAYWRIGHT_BASE_URL ?? "http://localhost:3000";
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(baseURL);
  await page.evaluate(() => localStorage.setItem("sanchay.auth.email", "qa@example.com"));
  await page.context().storageState({ path: "e2e/.auth-state.json" });
  await browser.close();
}
