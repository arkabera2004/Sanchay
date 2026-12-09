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

## Workarounds

(none yet)
