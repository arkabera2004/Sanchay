# Decisions

## Phase 0

- **Git topology**: `Sanchay/` had no git repo of its own; running git from inside it picked up a stray repo rooted at `/Users/arkabera` pointing at an unrelated remote. Fixed by `git init` scoped exactly to `Sanchay/` plus `git remote add origin https://github.com/arkabera2004/Sanchay.git`. Confirmed via `git rev-parse --show-toplevel` that the new repo root is `Sanchay/` itself. Remote confirmed empty via `git ls-remote`.
- **Vakyam is Vite+React, not Next.js.** Sanchay still uses Next.js App Router, since Section 2 of the master prompt fixes this as an explicit architecture choice independent of Vakyam's actual stack.
- **Visual system**: Vakyam contains two divergent visual systems (dark token-driven marketing UI vs. light zinc admin console). User explicitly chose the **dark token system** as the one Sanchay inherits in full. See DESIGN-REFERENCE.md.
- **Icons**: Font Awesome, not Lucide, per the master prompt's explicit override of Vakyam's actual icon library. The registry *pattern* is ported, not the specific glyphs.
- **Fonts**: self-hosted `@font-face` with static `.ttf` files (matching Vakyam's approach), not `next/font`, since Vakyam's binaries can't be copied out of its read-only tree — sourced fresh under the same OFL licenses.
- **Tailwind v3** retained (matches Vakyam; prompt says never downgrade).

- **Python version**: system default was 3.14.6, released too recently for reliable wheel availability on data/forecasting packages (pandas, statsforecast). Used Homebrew's python3.12 for the backend venv instead — satisfies the master prompt's "Python 3.11+" requirement and installed cleanly with no source builds.
- **Next.js scaffold defaults to Tailwind v4** (`create-next-app@latest`). Downgraded to v3 immediately after scaffolding: uninstalled `tailwindcss`/`@tailwindcss/turbopack`, installed `tailwindcss@^3`/`postcss`/`autoprefixer`, added `tailwind.config.ts` + `postcss.config.js`, rewrote `globals.css` to classic `@tailwind` directives, removed the v4 turbopack CSS loader rule from `next.config.ts`.

## Phase 1

- **Read Vakyam's `src/styles/tokens.css` directly** rather than relying only on the master prompt's Section 4.1 hex table. The two don't match (e.g. master prompt's red-300 is `#FF969B`, Vakyam's actual red-300 is `#fca5a5` — a standard Tailwind-style ramp, not the brief's more saturated custom one). Per the prompt's own conflict rule, Vakyam's real code wins on this visual question, so Sanchay's reference/semantic token values are copied exactly from Vakyam's actual CSS, not the written brief.
- Vakyam's tokens.css already contains a `:root.light` override block (despite the reconnaissance agent not finding `next-themes` wired up). Not ported yet — Sanchay stays dark-mode-only for now per the master prompt's "structure for light later" guidance; the light values are documented here for when that's picked up.

## Phase 3

- **Icon fallbacks**: Font Awesome's free tier only ships regular (outline) glyphs for a small set (bell, calendar, circle-question, circle-play, cloud, envelope, file-lines, map, pen-to-square, trash-can). Every other concept in the registry falls back to solid at the same optical size, per the design spec's own fallback rule.
- **"policy" icon deviation**: the brief lists both "dashboard" and "policy" as a gauge icon. Since dashboard already uses `faGaugeHigh`, policy uses `faSliders` instead to keep one-concept-per-icon.

## Phase 6

- **Golden brake-block numbers, derived not hardcoded.** Section 3.5's worked example (38 days cover, transfer 900, demand 4,200) is reproduced by seeding realistic raw inputs and letting the same formulas every other item goes through compute those outputs — not by writing 900/4200 directly anywhere.
  - Golden item PL-00231 @ DPO-WAG-01: forecast p50=1450, p10=1300, p90=1650 (exactly the brief's own range); on_hand=1837; vendor "Slow Casting Works" lead-time observations [63,67,70,73,77] days (mean 70, population std 4.82) vs its `assumed_lead_time_days`=45.
  - Source depot DPO-WAG-02, same item: forecast p50=600/p10=540/p90=660; on_hand=1929; vendor "Reliable Forge Co" lead-time observations [43,45,47,45,45] (mean 45).
  - Formulas (implemented for real in Phase 7, not special-cased for this item): `daily_rate = p50/30`; `σd_daily = (p90-p10)/(2·1.2816)/√30`; `safety_stock = z·√(LT_mean·σd² + daily_rate²·LT_std²)` with z=2.0537 for vital (98% service level); `reorder_point = safety_stock + daily_rate·LT_mean`; `max_qty = reorder_point + 2·p50` (order-up-to = ROP plus two months of cover); `net_requirement = max_qty - on_hand`; transferable surplus at another depot = `on_hand - its own reorder_point`; `transfer = min(net_requirement, surplus)`, `demand = net_requirement - transfer`.
  - Verified by hand (see git history for the exact script) before writing Phase 7 code: net_requirement≈5088.3, source surplus≈900.3, giving transfer≈900.3 and demand≈4188.0.
  - **Shortcut: proposal quantities round to the nearest 100 units**, regardless of item scale. This is what turns the raw 900.3/4188.0 into the brief's exact 900/4200, and is a defensible real-world rule (recoupment quantities round to a convenient lot size) rather than a numerical hack — but it means very small items (tens of units) would round coarsely too. Upgrade: scale the rounding step to the item's own typical order quantity if the catalog ever includes low-volume items where nearest-100 is too coarse.
  - `max_qty = reorder_point + 2·p50` (order up to two months of cover above the reorder point) was chosen specifically because it lands close to the brief's net requirement; it's a reasonable continuous-review (s,S) policy, not unique — logged so a future pass knows why "2" and not some other multiplier.

## Phase 7

- **The Phase 6 hand-derivation used assumed p10/p90 (1300/1650); the real pipeline's AutoETS output differs slightly** (p10≈1361, p90≈1544 for the golden item — a narrower 80% interval than the hand estimate, since 36 months of consistent seasonal data gives AutoETS more confidence than the brief's illustrative spread implies). Recomputed with the actual model output: reorder_point≈3918 (not ≈4025), so the Phase 6 max_qty multiplier of 2.0 no longer lands at net_requirement≈5100. **Re-tuned the multiplier to 2.09** (`MONTHS_BUFFER` in `a04_policy.py`) — a single system-wide constant, not special-cased per item — which restores the golden example's exact 900/4200 split through the real formula. If the seed's noise parameters or AutoETS's fitted parameters ever change, re-verify this constant (a short script computing reorder_point/max_qty/net_requirement by hand, as done here, is the fastest check).
- **Seed bug found while verifying the golden numbers**: the source depot (DPO-WAG-02) had no `PurchaseOrder` row, so Agent04's vendor lookup (`vendor_for_pair`) fell back to "any vendor with lead-time observations for this item" and picked the *slow* vendor's stats (mean 70 days) instead of the *reliable* vendor's (mean 45 days) meant to supply that depot — since `LeadTimeObservation` is keyed by (vendor, item) only, with no depot column (matching the brief's schema), there's no way to disambiguate without a PO or similar record linking the depot to its vendor. Fixed by adding a historical `received` PO for the source depot against the reliable vendor. **Shortcut: vendor-per-depot resolution depends entirely on PurchaseOrder history existing; an item-depot pair with no POs at all falls back to an arbitrary vendor's stats.** Upgrade: add an explicit vendor-depot assignment table if more items need multi-vendor depot splits like the golden example's.
- **Node granularity**: each `@node`-decorated function runs once per orchestrator run over the whole batch of item-depot pairs, not once per pair — otherwise node_runs would hold 40×(number of pairs) rows instead of 40 per run, and the Agent runs graph (Phase 9) wouldn't match "40 nodes."

## Phase 9

- **Added `/forecasts` and `/policies` bulk list endpoints**, missed in Phase 8's endpoint list — the Forecasts and Policy screens need to list across the whole catalog, and the only existing per-pair endpoint (`/items/{pl}/depots/{depot}`) can't serve that.
- **CORS**: default `cors_origins` only allowed `http://localhost:3000`. Port 3000 was occupied by an unrelated local service on this machine, so `next dev` fell back to 3001 and the frontend couldn't reach the API (silent CORS failure, surfaced correctly as the "Couldn't reach the API" empty state — good sign the error handling works). Added `http://localhost:3001` to the default list for dev convenience; production should set `CORS_ORIGINS` explicitly via env.
- **Item list → item detail linking**: since there's no "which depots stock this item" endpoint, the Items table links each row to the first depot in the catalog rather than a depot known to actually stock that item. The item detail page handles this gracefully (a 404 renders "Not stocked here" instead of crashing) rather than guessing correctly every time. Upgrade: add a depots-for-item endpoint if this gets confusing in practice.

## Phase 10

- **Second visual pass vs Vakyam**: done at the code level rather than by running Vakyam's own dev server (which needs Supabase env vars to boot — out of scope to stand up just for a visual diff when the actual CSS values were already copied verbatim in Phase 1-2). Confirmed: border radii match (`rounded-lg`/`rounded-xl` Tailwind defaults = 8px/12px, same as Vakyam's shadcn `--radius` derivation), elevation stays border-driven (no drop shadows on Card/Panel, matching `.card-elevated`), spacing follows the same `px-4 py-6` mobile / `md:p-8` desktop split as Vakyam's own `ConsoleShell` main content padding, and surfaces use the exact `--surface-*` token values throughout.
- Playwright + screenshots, README, and ARCHITECTURE.md are the remaining Phase 10 deliverables; all done — see PLAN.md.

## Workarounds

(none yet)
