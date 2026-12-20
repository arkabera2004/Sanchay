# Stage 7 — Screens (Board 2)

A Next.js 16/React 19/TypeScript/Tailwind 4 app at `web/`, built against
the already-merged Stage 6 API. 24 commits. Unlike Stages 1-6, this one
was built and verified interactively in Chrome throughout rather than
purely by automated test - most of the real bugs below were only
findable that way (a wrong value that still typechecks and still
renders *something* doesn't fail a test).

## S7.00/S7.01: scaffold and design tokens

`create-next-app` at `web/` (App Router, TypeScript, Tailwind). Board 1
named Next.js 15; the latest stable at scaffold time was 16.5.3 - used
that rather than pinning to a stale version (logged in DECISIONS.md).
Cache Components (a new Next 16 feature, on by default in the
template) was turned off: every Sanchay screen reads live,
request-time data with no cacheable shell for it to prerender.

Design tokens (`globals.css`'s `@theme` block) hex-matched from Board
2's own colour card, not approximated: ink `#16181D`, body `#5E6370`,
muted `#7A7F8C`, line `#E8E8EC`/`#D9D9E0`, surface `#F7F7F8`/`#EFEFF2`,
action `#C9480A`/`#FFF0E6`, pass `#16A06A`/`#E7F6EF`, fail
`#E5484D`/`#FDECEC`, amber `#B87400`/`#FFF4DC`, violet
`#7C5CFF`/`#F1EDFF`; Inter Tight as the only font; the primary-button
gradient `#E8680F` to `#B53E07`. `web/src/config/products/sanchay.ts`
holds the product nav structure and the Phase-1 simulated identity
(`stores_officer`/`WD-A` - Board 3 S6.17's header-trust model, no real
auth yet).

## Mutations: Server Actions, not a REST client

Every POST/PUT (decide, undo, comment, mark-reviewed, run now, policy
draft/preview/send, source test/extract, ask) is a Next.js Server
Action (`web/src/lib/actions.ts`) called directly from client
components. These run server-side, so no CORS setup or backend change
was needed to reach the FastAPI service from the browser - the
alternative (client-side `fetch` straight to `:8010`) would have
needed `CORSMiddleware` added to `api/main.py`, which this pass avoided
by design.

## S7.02: shared components

Built: `AppShell`/`Sidebar` (grouped nav, live counts, real freshness
footer), `Chip`, `StatCard`, `Sparkline`, `CoverBar`, `AccuracyBar`,
`SegmentedTabs`, `Banner`, `ConfirmDialog`, `ReasonDialog`,
`OptionTiles`, `DecisionPanel`, `ForecastChart` (inline SVG -
history/forecast/range band/AAC line/today marker/dashed similar-item
series), `BodhamPanel` (slide-over), `ItemsFilterBar`.

**Not built, logged as a deliberate scope cut**: Board 2's rule "every
select, dialog, date field and checkbox is a custom component - no
native browser controls" is only half honoured. Dialogs are custom
(`ConfirmDialog`/`ReasonDialog`/`BodhamPanel`); depot/pattern/
criticality pickers and the reject-reason/lead-time radios use plain
native `<select>`/`<input type="radio">`/`<input type="checkbox">`
instead of custom `Select`/`Combobox`/`Checkbox`/`Radio` components, and
there's no standalone `Toast` component (each mutating screen shows its
own inline ephemeral message instead). Functionally equivalent;
visually and semantically a native-control shortcut, not the bespoke
control Board 2 asked for.

## S7.03: all 11 screens

Items, Item detail (Forecast tab only - Stock policy/History/Sources
tabs from the mock aren't separate tabs; Forecast already surfaces
their numbers), Exceptions, Proposal review, Home, Weekly run, Depots,
Forecast accuracy, Stock policy, Data sources, Proposals list, plus
Audit log (reused, no new design, per Board 2).

**Weekly run's known gap**: core has no real async run state
(CONTRACT-GAPS.md) - `POST /sanchay/runs?sync=true` blocks for the
run's full ~5-9 minutes. There is no true live-ticking progress mid-run,
only the final step-by-step record once it completes (and the pile of
`ctx.log()` rows along the way, rendered as a real but not truly *live*
log). The mock's Pause/Stop controls aren't wired for the same reason.
`RunNowButton` compensates by navigating to `/run` immediately so the
officer watches that page (an eventual real refresh) rather than
whichever screen they clicked "Run now" from.

## S7.04: all 13 states reachable

S01/S02/S03/S04/S06/S07/S08/S09/S10/S11/S12 via the backend's own
`?state=` fixture wiring (S6.18) or the real trigger; S05 via
`GET /sanchay/snapshot`'s real `stale` flag (routed correctly now that
Home fetches two different fixture-backed endpoints needing two
different state allow-lists, see bug list); S02 (Items loading) via a
genuine Next.js `loading.tsx` skeleton, since it's an in-flight
condition, not a fixture; S13 (Weekly run failed) via a small
frontend-only fixture, since Weekly run reads core's generic
`GET /runs`, which has no `state` concept at all.

## S7.05: interaction rules

Done: Indian number grouping (`toLocaleString("en-IN")`), PL numbers
rendered exactly as returned (`"3010 2217"`, matching Board 2's rule
since the API already formats them that way - S6.21), days-of-cover
colour thresholds (red <30/amber 30-59/ink otherwise, `CoverBar`'s
`coverTone()`), proposed-AAC change colour (red >+10%/green <-10%),
confidence chips (High/Medium/Low, never hidden), a range always shown
next to a forecast figure, tables keep filters in the URL query,
search debounced 250ms, dialogs close on their own Cancel (not
Escape-bound - a small omission), undo offered for 30 minutes writing
its own audit event.

**Not done**: money is not rendered as "Rs 18.4 lakh" - `toLocaleString`
gives correct Indian digit grouping (e.g. "64,97,79,036") but not the
lakh/crore word abbreviation Board 2's example shows; keyboard
shortcuts (`/` to focus search, `J`/`K` row navigation) aren't wired;
dialogs don't trap focus or return it to the opening button on close.

## Real bugs found and fixed (all via live Chrome testing)

Each of these existed in committed code and would have shipped if this
pass had stopped at code review - none were caught by `tsc`/`eslint`,
only by actually clicking through the screens against live data:

1. **Double-encoded `pl`/`depot` route params** - `items/[pl]/[depot]`
   re-`encodeURIComponent`'d a value Next had already left encoded,
   so every multi-word PL 404'd. Fixed with `decodeURIComponent` first.
2. **Steady's AICc scores rendered as SHAP percentages** - "What
   drives this forecast" showed `aicc_ses: 32352%` for Steady pairs,
   since `drivers` is a generically-typed dict reused for unrelated
   numbers across patterns. Restricted the card to Seasonal only.
3. **Sidebar's "Last extract" was a hardcoded placeholder string** -
   never wired to data at all (`AppShell` now fetches
   `GET /sanchay/snapshot` and passes the real `as_of` through).
4. **Weekly run showed `log` as a step's status** and double-counted
   totals - `node_runs` has one `status='log'` row per `ctx.log()`
   call plus, only on normal return, one terminal `done`/`failed` row;
   a step that pauses for consent (recoupment_planner, every real run)
   never gets that terminal row, so "last row wins" picked up its
   last log line instead. Now derives status/duration/totals from each
   step's terminal row only, with "Waiting for you" for the no-terminal
   case.
5. **Proposal status literal mismatch** - `decide_proposal()` stores
   `status` as the literal decision string (`"approve"`/`"change"`/
   `"reject"`), never past-tense `"approved"`/`"rejected"`. Every
   screen that displayed or filtered on it used the wrong literal -
   decided proposals showed raw lowercase text with no chip colour,
   and the Proposals list's Approved/Rejected tabs always read 0.
6. **Proposals list tab counts came from one already-paginated page**
   - `data.rows.filter(...).length` on a 50-row page undercounted
   badly against 345 real rows. Now fetches each status bucket.
7. **Items screen's search/filter bar was never wired at all** - the
   whole screen rendered unfiltered regardless of the (merely
   decorative) search box; `q`/`depot`/`pattern`/`criticality` weren't
   even read from the URL. Built `ItemsFilterBar` for real.
8. **Multi-word item search was unreachable** - `GET /sanchay/items`
   stripped spaces from the query before comparing it against *both*
   the PL number and the description; right for PL numbers
   ("30102217" should find "3010 2217"), wrong for names ("wear
   plate" -> "wearplate" never matches "Wear plate"). Split into two
   needles.
9. **`days_of_cover: null` crashed `CoverBar`/`ItemDetail`** - a pair
   with 0 forecast demand this cycle has no meaningful cover figure;
   the backend already returns `null` for exactly this (undocumented
   in the TS types until now). Both components now render "No
   forecast" gracefully.
10. **`?state=` was never read on the Home route at all** - `app/
    page.tsx` ignored `searchParams` entirely, so `?state=s01` quietly
    rendered real data instead of the fixture.
11. **3 of 13 states weren't reachable** - S02 (no loading.tsx), S05
    (no stale-banner wiring on Home), S13 (Weekly run has no fixture
    concept at all). All three closed this pass (see S7.04 above).

Two of these ((5) and (8)) are genuine, previously-undetected backend
bugs from Stage 6, not frontend mistakes - found only because the
frontend finally exercised those code paths against real multi-word
item names and real decided proposals.

## Verification

- `npx tsc --noEmit` clean; `npx eslint .` clean (run after every
  commit, not just at the end - caught the `Date.now()`-in-render
  purity violation and an unescaped-apostrophe lint error along the
  way).
- Every screen manually exercised against the live API in Chrome with
  a full, real 2,840-pair weekly run loaded - not fixture data alone.
- Full mutation round-trips confirmed for real: approve -> undo
  -> reject-dialog-cancel, mark-forecast-reviewed, Ask Bodham (written
  fallback, no LLM key), policy draft -> preview -> change history,
  run extract now -> extract history.
- Backend regression tests added for the two Stage-6 bugs this pass
  found: `test_items_search_matches_multi_word_description`,
  `test_accuracy_by_pattern_covers_present_patterns`'s new per-row
  assertions (unrelated gap closed alongside, see below).
- `PYTHONPATH="." .venv/bin/python -m pytest tests/sanchay -q` ->
  **297 passed** (up from 294 at the end of Stage 6 - 3 new backend
  tests from gaps found this pass). `ruff check .` clean.

## Incidental Stage 6 API gaps closed while building against real data

Building the Accuracy screen against screen 08's mockup surfaced three
fields Board 3's own formulas ask for that `AccuracyOut` never
returned, all computed from data the endpoint already reads (no new
query cost): `PatternAccuracy.aac_accuracy_pct` and `.pairs_scored`
(the by-pattern table's "AAC method"/"Items" columns), `bias_pct`
(Board 3's own formula: `sum(forecast - actual) / sum(actual)`), and
`low_confidence_count`.

## What a future pass should pick up

- The custom `Select`/`Combobox`/`Checkbox`/`Radio`/`Toast` components
  Board 2 asks for, in place of the native controls used here.
- Lakh/crore money formatting on the frontend (board rule, not yet
  implemented - raw Indian-grouped numbers only).
- Keyboard shortcuts (`/` search focus, `J`/`K` row navigation), dialog
  focus trapping/return.
- Item detail's Stock policy/History/Sources tabs as real separate
  tabs rather than folded into Forecast.
- `backtest_accuracy_pct`/`aac_accuracy_pct` can go negative in the
  real API (no floor at 0, despite Board 3's formula saying "floored
  at 0") - a pre-existing Stage 4/6 gap, not introduced here, left
  unfixed since it touches several already-tested computations.
