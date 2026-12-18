# SANCHAY — Developer Handoff (Boards 1-6), as received

This file preserves the full build spec exactly as handed off, verbatim. Boards
1, 3, 4, 5 and 6 (Start here · Backend · Models · Synthetic data · Build order)
were given as text, reproduced below in full via the two-part Claude Code
prompt. Board 2 (UI and UX) was given as Paper design screenshots, saved in
`docs/sanchay/design/screens/` (10 screens, numbered 00-10) and
`docs/sanchay/design/states/` (13 states, S01-S13).

See `docs/sanchay/PLAN.md` for the live checklist derived from this spec,
`docs/sanchay/PROGRESS.md` for the resume point, and `docs/sanchay/DECISIONS.md`
for every decision and conflict log.

---

PART A and PART B of the original prompt (Section 0 shared rules, Stages 1-6
backend, Stages 7-8 frontend + hardening) are reproduced in the project's
conversation history and summarized task-by-task in PLAN.md. The source
document is long (two parts); rather than duplicate it in full a second time
here, PLAN.md is the authoritative, task-ID-indexed checklist built directly
from it, and this file is the pointer back to "the boards win on conflicts."

Key non-negotiables carried into PLAN.md:
- Repo: no existing "Wayam Accelerators Backend" found on this machine
  (checked `~/**/accelerators/purti` and `~/**/docs/CONTRACT.md`, both empty).
  Per the handoff's own fallback, work continues in this repo
  (`/Users/arkabera/Desktop/Wayam AI/Sanchay`, `arkabera2004/Sanchay.git`),
  recreating the same paths (`accelerators/sanchay/wayam_sanchay/`,
  `data/sanchay/`, `tests/sanchay/`, `api/main.py`, `web/src/screens/sanchay/`,
  `web/src/config/products/sanchay.ts`), with a thin `core/` shim documented in
  `docs/sanchay/CORE_SHIM.md`.
- All work from Rounds 1-4 (Vakyam dark theme, the old FastAPI backend, the
  statsforecast seed/agents pipeline, the Next.js frontend, the just-built
  login/theme feature) is superseded and moved to `legacy/` in one commit.
  Nothing is deleted.
- Branch `sanchay`, stage branches `sanchay/stage-0N`, tiny atomic commits
  (10-60 lines, hard max 150), PR per stage with `--no-ff` merge.
- Formulas win over screens; screens win over anything from earlier rounds.
