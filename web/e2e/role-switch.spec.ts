import { test, expect } from "@playwright/test";

// T4: the sidebar's "Viewing as" switcher (Sidebar.tsx / lib/identity.ts).
// Run against the analytics servers: BASE_URL=http://localhost:3020 npx playwright test e2e/role-switch.spec.ts

async function switchViewer(page: import("@playwright/test").Page, role: "stores_officer" | "controlling_officer") {
  // Sidebar.tsx does a hard window.location.reload() after setting the
  // role cookie (router.refresh() didn't reliably re-render server
  // components with the new identity). page.waitForLoadState("load")
  // right after selectOption can resolve against the page's EARLIER,
  // already-fired load event instead of the reload's new one (a race,
  // not a real wait) - polling the select's own value survives the
  // reload regardless of timing.
  await page.getByLabel("Viewing as").selectOption(role);
  await expect(page.getByLabel("Viewing as")).toHaveValue(role, { timeout: 10_000 });
}

// A freshly-navigated page can resolve "load" before the first card's
// server-rendered content has actually painted (an empty .card read
// seen intermittently otherwise) - wait for real text before reading it.
async function firstCardText(page: import("@playwright/test").Page): Promise<string> {
  const card = page.locator(".card").first();
  await expect(card).not.toHaveText("", { timeout: 10_000 });
  return card.innerText();
}

test.describe("role switch: analytics scoping", () => {
  test("Controlling officer sees a larger inventory stock value than WD-A, and the depot filter still narrows it", async ({ page }) => {
    await page.goto("/analytics/inventory");
    const wdaValue = await firstCardText(page);

    await switchViewer(page, "controlling_officer");
    await page.goto("/analytics/inventory");
    const allDepotsValue = await firstCardText(page);
    expect(allDepotsValue).not.toBe(wdaValue);

    await page.getByLabel("Filter by depot").selectOption("WD-A");
    await page.waitForURL(/depot=WD-A/);
    const filteredBackToWda = await firstCardText(page);
    expect(filteredBackToWda).toBe(wdaValue);
  });

  test("switching back to Stores officer restores WD-A's figures", async ({ page }) => {
    await page.goto("/analytics/inventory");
    const wdaValue = await firstCardText(page);

    await switchViewer(page, "controlling_officer");
    await page.goto("/analytics/inventory");
    const allDepotsValue = await firstCardText(page);
    expect(allDepotsValue).not.toBe(wdaValue);

    await switchViewer(page, "stores_officer");
    await page.goto("/analytics/inventory");
    const restored = await firstCardText(page);
    expect(restored).toBe(wdaValue);
  });
});

test.describe("role switch: proposal rights", () => {
  test("a proposal outside WD-A is view-only for Controlling officer, with the existing rights explanation", async ({ page, request }) => {
    // list_proposals has no depot query param (it's ignored, not a
    // filter) - fetch a batch and filter by depot_code client-side.
    const res = await request.get("http://127.0.0.1:8020/sanchay/proposals?status=pending&workspace=default&page_size=50", {
      headers: { "X-Role": "controlling_officer" },
    });
    const rows = (await res.json()).rows as { id: number; depot_code: string }[];
    const notWdA = rows.find((r) => r.depot_code !== "WD-A");
    test.skip(!notWdA, "no pending proposal outside WD-A in the first 50");

    await page.goto("/proposals?status=pending");
    await switchViewer(page, "controlling_officer");
    await page.goto(`/proposals/${notWdA!.id}`);

    await expect(page.getByText("You can view this proposal")).toBeVisible();
    await expect(page.getByText(/only the stores officer for/i)).toBeVisible();
    await expect(page.getByRole("button", { name: "Approve", exact: true })).toBeDisabled();

    // view-only still permits commenting, same as the stores_officer case
    // this suite is modeled on (e2e/sanchay.spec.ts's "View-only" test)
    const note = page.getByLabel("Send a comment");
    await note.fill("Reviewed as controlling officer.");
    await page.getByRole("button", { name: "Comment", exact: true }).click();
    await expect(page.getByText("Reviewed as controlling officer.").first()).toBeVisible();
  });

  test("a WD-A proposal is still decidable for Stores officer after switching away and back", async ({ page, request }) => {
    const res = await request.get("http://127.0.0.1:8020/sanchay/proposals?status=pending&workspace=default&page_size=50", {
      headers: { "X-Role": "stores_officer", "X-Depot": "WD-A" },
    });
    const rows = (await res.json()).rows as { id: number; depot_code: string }[];
    const atWdA = rows.find((r) => r.depot_code === "WD-A");
    test.skip(!atWdA, "no decidable pending proposal at WD-A in the first 50");

    await page.goto("/proposals?status=pending");
    await switchViewer(page, "controlling_officer");
    await switchViewer(page, "stores_officer");
    await page.goto(`/proposals/${atWdA!.id}`);

    await expect(page.getByRole("button", { name: "Approve", exact: true })).toBeEnabled();
  });
});
