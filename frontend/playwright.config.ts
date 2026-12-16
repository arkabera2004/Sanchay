import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  // All specs share one live dev-server backend (no per-test fixtures/mocking),
  // so parallel workers race on the same proposals/exceptions/runs — fully
  // serial avoids that instead of making every test defensively re-check state.
  fullyParallel: false,
  workers: 1,
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL ?? "http://localhost:3000",
    viewport: { width: 1440, height: 900 },
  },
  reporter: [["list"]],
});
