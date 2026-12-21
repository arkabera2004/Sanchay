import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 15_000,
  use: {
    // Next.js Server Actions validate the request's Origin header against
    // the host it's bound to - 127.0.0.1 and localhost are treated as
    // different origins even for the same server, so a mismatch here
    // silently fails every mutating test (the click does nothing, no
    // visible error - this is exactly what tripped up the "diff tag" and
    // "Test connection" tests until this was found).
    baseURL: process.env.BASE_URL ?? "http://localhost:3010",
  },
  // Runs against `next start` (production build), not `next dev` -
  // Turbopack's dev server has a known incremental-task-graph panic under
  // concurrent load (S8.05 found it crashing mid-suite with a `MustExist:
  // task was collected by GC` internal panic - a Next.js/Turbopack bug,
  // not an app bug). `next start` serves the already-built app with no
  // such incremental graph, and is also what a real deployment runs.
  webServer: process.env.BASE_URL
    ? undefined
    : {
        command: "npm run start -- --port 3010",
        url: "http://localhost:3010",
        reuseExistingServer: !process.env.CI,
        timeout: 30_000,
      },
  reporter: [["list"]],
});
