# Reference screenshot index

Maps each screenshot file (unchanged, original names) to its identity, read
2026-12-22 against the live Paper file. Used to key `REQUIREMENTS.md`'s
`R-UI-*` and `R-AG-*` rows. Do not rename the source files.

## `ref/` — screens and states (Paper page 02), 1440x900 artboards

| File | Identity |
|---|---|
| `Screenshot 2026-12-22 at 12.41.25.png` | 01 · Home · Weekly brief |
| `Screenshot 2026-12-22 at 12.41.41.png` | 00 · Shell template |
| `Screenshot 2026-12-22 at 12.41.53.png` | 02 · Exceptions · Queue |
| `Screenshot 2026-12-22 at 12.42.05.png` | 03 · Items · List |
| `Screenshot 2026-12-22 at 12.42.18.png` | 04 · Item · Forecast and policy |
| `Screenshot 2026-12-22 at 12.42.32.png` | 05 · Proposal · Review and approve (PR-0412, waiting) |
| `Screenshot 2026-12-22 at 12.42.49.png` | 06 · Depots · Cover |
| `Screenshot 2026-12-22 at 12.43.00.png` | 07 · Weekly run · Live |
| `Screenshot 2026-12-22 at 12.43.29.png` | 08 · Forecast accuracy |
| `Screenshot 2026-12-22 at 12.43.43.png` | 09 · Stock policy |
| `Screenshot 2026-12-22 at 12.43.52.png` | 10 · Data sources |
| `Screenshot 2026-12-22 at 12.44.30.png` | S01 · First use · Nothing connected |
| `Screenshot 2026-12-22 at 12.44.44.png` | S02 · Items · Loading |
| `Screenshot 2026-12-22 at 12.44.56.png` | S03 · Exceptions · All clear |
| `Screenshot 2026-12-22 at 12.45.09.png` | S04 · Items · No results |
| `Screenshot 2026-12-22 at 12.45.18.png` | S05 · Home · Data is stale |
| `Screenshot 2026-12-22 at 12.45.35.png` | S06 · Item · Low confidence forecast |
| `Screenshot 2026-12-22 at 12.45.45.png` | S07 · Item · New item, no history |
| `Screenshot 2026-12-22 at 12.45.56.png` | S08 · Item · Ask Bodham open |
| `Screenshot 2026-12-22 at 12.46.06.png` | S09 · Proposal · Approve confirmation (dialog) |
| `Screenshot 2026-12-22 at 12.46.18.png` | S10 · Proposal · Approved |
| `Screenshot 2026-12-22 at 12.46.36.png` | S11 · Proposal · Reject with reason (dialog) |
| `Screenshot 2026-12-22 at 12.46.47.png` | S12 · Proposal · View only |
| `Screenshot 2026-12-22 at 12.46.59.png` | S13 · Weekly run · Failed at step 3 |

## `developerhandoff/` — Boards 1-6 (Paper page 03), tiled scroll captures

| File | Identity |
|---|---|
| `Screenshot 2026-12-22 at 12.49.19.png` | H1 Start here (1/2): use case, roles, scope |
| `Screenshot 2026-12-22 at 12.49.32.png` | H1 Start here (2/2): six agents, repo layout, stack, definition of done |
| `Screenshot 2026-12-22 at 12.49.51.png` | H2 UI and UX (1/3): design tokens, screens table |
| `Screenshot 2026-12-22 at 12.50.01.png` | H2 UI and UX (2/3): states table, interaction rules (1/2) |
| `Screenshot 2026-12-22 at 12.50.12.png` | H2 UI and UX (3/3): interaction rules (2/2), components, frontend acceptance |
| `Screenshot 2026-12-22 at 12.50.26.png` | H3 Backend (1/3): module layout, workflow steps (1/2) |
| `Screenshot 2026-12-22 at 12.50.37.png` | H3 Backend (2/3): workflow steps (2/2), tables |
| `Screenshot 2026-12-22 at 12.50.51.png` | H3 Backend (3/3): formulas (daily_rate..transfer_qty) |
| `Screenshot 2026-12-22 at 12.51.01.png` | H3 Backend: API table, linked tools, rights/audit |
| `Screenshot 2026-12-22 at 12.51.10.png` | H3 Backend: API table (cont.), backend acceptance |
| `Screenshot 2026-12-22 at 12.51.23.png` | H4 Models (1/3): pipeline, cleaning/labels, forecaster table start |
| `Screenshot 2026-12-22 at 12.51.34.png` | H4 Models (2/3): four forecasters, one trained model |
| `Screenshot 2026-12-22 at 12.51.45.png` | H4 Models (3/3): range/confidence/backtest, targets, model code rules |
| `Screenshot 2026-12-22 at 12.51.58.png` | H5 Synthetic data (1/3): ground rules, size of data set |
| `Screenshot 2026-12-22 at 12.52.07.png` | H5 Synthetic data (2/3): files table, demand generation formulas |
| `Screenshot 2026-12-22 at 12.52.19.png` | H5 Synthetic data (3/3): stock/orders/vendors, cases planted |
| `Screenshot 2026-12-22 at 12.52.29.png` | H5 Synthetic data: cases planted (cont.), self-checks, when real data arrives |
| `Screenshot 2026-12-22 at 12.52.43.png` | H6 Build order (1/2): stages 1-6 |
| `Screenshot 2026-12-22 at 12.52.52.png` | H6 Build order (2/2): stages 6-8, commands, tests |
| `Screenshot 2026-12-22 at 12.53.04.png` | H6 Build order: working rules, open points, what to send back |

## `agentgraph/` — Paper page 01, 1 artboard across 2 scroll captures

| File | Identity |
|---|---|
| `Screenshot 2026-12-22 at 13.06.11.png` | Agent graph (top half): header, Agent 01 Data Intake, Agent 02 Demand Profiler, Agent 03 Forecaster, Agent 04 Stock Policy (start) |
| `Screenshot 2026-12-22 at 13.06.24.png` | Agent graph (bottom half): Agent 04 Stock Policy (rest), Agent 05 Cover Monitor, Agent 06 Recoupment Planner, item card example, "How Sanchay runs" |

## `systemdesignprompt/`

`Prompt 1.txt` through `Prompt 5.txt` — architecture/engineering rules only
(2-tier tokens, semantic Tailwind, icon registry, primitives, accessibility,
motion). Per the plan's conflict rule, their dark-theme/Michroma/Geist/fleet
visual content does not apply to Sanchay.
