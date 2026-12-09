# Design Reference — Vakyam

Vakyam lives at `/Users/arkabera/Desktop/Wayam AI/vakyam` (read-only; never edited). It is the visual reference for Sanchay's frontend.

## Framework / versions

- **Vite 5.4.19** + React 18.3.1 + React Router 6.30.1 (NOT Next.js, despite the master prompt's default assumption — Sanchay still uses Next.js App Router per its own explicit tech-stack spec, see DECISIONS.md).
- Tailwind CSS **v3.4.17** (`tailwind.config.ts` + `postcss.config.js`, no `@theme`).
- TypeScript 5.8.3. Backend: Supabase. Tests: Vitest + Playwright.
- shadcn/ui scaffolding present (`components.json`, baseColor "slate").

## Two visual systems found

1. **Dark, token-driven marketing UI** (`src/styles/tokens.css`, `src/index.css`, `Index.tsx`, `HeroSection.tsx`, `VoiceChatCard.tsx`) — black page background, Michroma + Geist, full reference→semantic token architecture, border-driven flat elevation (no drop shadows except Modal/voice-orb glow).
2. **Light, zinc-based admin console** (`src/console/ConsoleShell.tsx` + `src/console/ui.tsx`) — white sidebar, Lucide icons, hand-rolled `Btn`/`Panel`/`Stat`/`Pill` primitives, accent `#E2703A`.

**Decision: Sanchay inherits system 1 (dark tokens) in full.** See DECISIONS.md.

## Design tokens (system 1, from `src/styles/tokens.css`)

Two-tier architecture, exactly matching the master prompt's Section 4 structure:

- **Reference tokens** (`--ref-*`, never consumed directly by components): gray 50–950 (16 steps), red/purple/blue/cyan/teal/green/yellow/amber/orange/deep-orange ramps (11 steps each).
- **Semantic tokens**: `--text-{primary,secondary,tertiary,quaternary,on-color}`, `--icon-*` (mirrors text), `--stroke-{default,active,muted,disabled,on-color}` (white-alpha in dark mode), `--surface-{page-background,container,raised,raised-x2,action,scroll-bar}`, `--action-{primary,secondary,tertiary}-{default,hover,focused,disabled,content}`, `--feedback-{success,info,neutral,warning,error}-{content,icon,stroke,background}`.
- Dark-mode-first: `:root` IS dark. Light mode via a `.light` class override (wiring for the toggle itself wasn't found — Sanchay implements dark mode only for now, per the master prompt's "structure for light later" guidance).
- Typography scale tokens: Michroma display scale (`--display-6xl` 64px → `--display-base` 14px) and Geist functional scale (`--text-5xl` 48px → `--text-xs` 12px), each paired with a line-height token.
- Icon size tokens: `--icon-size-xs` (12px) → `--icon-size-3xl` (28px).

## Fonts

- **Michroma** (weight 400 only, display) + **Geist** (variable 100–900, functional). Self-hosted via plain `@font-face` rules in `src/index.css`, pointing at static `.ttf` files under `public/fonts/{Geist,Michroma}/` with bundled OFL licenses. Not `next/font`, not a Google Fonts CDN.
- Sanchay ports the same self-hosting approach (global stylesheet `@font-face`, not `next/font`) using equivalent open-license Michroma/Geist font files, since Vakyam's actual binary font files cannot be copied out of a read-only reference project — sourced fresh under the same OFL terms.

## Icons

- Vakyam actually uses **Lucide React**, direct named imports, no wrapper component — despite a stale comment in `tokens.css` claiming "Font Awesome (solid)".
- Sanchay uses **Font Awesome** per its own explicit spec (supersedes Lucide). The *registry pattern* (one concept → one icon, wrapped by a single component, no direct library imports elsewhere) is ported from the architectural intent, not from Vakyam's actual Lucide usage.

## Layout shell

- Vakyam's dark marketing side has **no sidebar** — simple top nav (`Header`/`Footer`).
- Vakyam's light `ConsoleShell` has a 232px white sidebar with grouped nav + icon/label rows — this is a different visual language (light, rectangular, text+icon rows) from what the master prompt's Section 7.1 describes (narrow 64–72px dark icon-only column, 36–40px round buttons).
- **Sanchay follows Section 7.1's spec directly for the sidebar**, styled with the ported dark tokens — there's no dark-system sidebar in Vakyam to conflict with, so the written spec is primary here.

## Component patterns worth reusing (adapted into the dark token system)

- `Panel`/`PanelHeader` → Sanchay `Card` (rounded-xl, bg-raised, border-muted).
- `Pill` (8 tone variants) → Sanchay `StatusBadge`/`FilterChip`.
- `Stat` (big-number KPI) → Sanchay `MetricCard`, using Michroma for the number (tabular-nums).
- `SegmentBar`/`Bar` → segmented progress bar for Cover Health.
- `KV` → label/value row pattern for item detail panels.
- Hand-rolled inline SVG charts (donut via `stroke-dasharray`, line via manual `points`) — no chart library in Vakyam. Sanchay may use Recharts per its own stack table if inline SVG proves insufficient for the forecast p10–p90 band chart; log the choice in DECISIONS.md when made.
- No map library in Vakyam. Sanchay's `DepotMap` is a muted dark stage with manually plotted dots from lat/lng — no map library for now, per the master prompt.

## Spacing / radius / elevation conventions

- `--radius: 0.75rem` (12px) base; console Panel/Modal use `rounded-xl` (12px), buttons/inputs `rounded-lg` (8px), pills `rounded-full`.
- `.card-elevated`: `border-radius: 16px`, 1px `--stroke-muted` border, hover lifts `translateY(-1px)` + border brightens, 180ms ease.
- Elevation is border-driven (thin 1px alpha-white borders), not shadow-driven — shadows reserved for modals and the voice-orb glow effect only.
