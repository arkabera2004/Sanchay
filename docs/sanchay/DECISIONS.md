# Decisions

## Repo resolution (Section 0.2)

Searched for an existing "Wayam Accelerators Backend" repo (`core/`,
`accelerators/purti`, `accelerators/sankalp`, `api/main.py`, `web/`,
`docs/CONTRACT.md`) with:
```
find ~ -maxdepth 6 -type f -path "*accelerators/purti*" -name "*.py"
find ~ -maxdepth 6 -name CONTRACT.md -path "*docs*"
```
Both empty. Per the handoff's own fallback, continuing in this repo
(`/Users/arkabera/Desktop/Wayam AI/Sanchay`, `arkabera2004/Sanchay.git`),
recreating the same paths. A thin `core/` shim will be documented in
`docs/sanchay/CORE_SHIM.md` once Stage 1 reaches it (S1.06).

## Everything from Rounds 1-4 is superseded

The repo already contained a full prior build (Vakyam dark theme port,
FastAPI + statsforecast backend, Next.js frontend, a just-finished demo
login/theme feature). Per Section 0.1's priority order, the handoff boards
win over all of it. Moving it to `legacy/` in one commit (S0.04) rather than
deleting it, per Section 0.6 and the general rule to never delete without
being asked.

## Workarounds

(none yet)
