# Analytics rights check (V4)

No separate `depot_officer` role exists (per F0.6's design decision);
the established pattern throughout the app is `stores_officer` + an
`X-Depot` header, same as `_proposal_rights`. `_effective_depot()` in
`api.py` applies that pattern to every analytics endpoint: a
`stores_officer` with an `X-Depot` header is pinned to their own depot
regardless of any `depot=` they pass; `controlling_officer`/`admin`/
`view_only` are unrestricted.

Verified with `scripts/analytics_rightscheck.py` against all 6 GET
endpoints with `X-Role: stores_officer, X-Depot: WD-D`:

| Page | Ignores `depot=WD-A` spoof | Matches `controlling_officer?depot=WD-D` |
|---|---|---|
| inventory | yes | yes |
| abc-ved | yes | yes |
| consumption | yes | yes |
| vendors | yes | yes |
| orders | yes | yes |
| impact | yes | yes |

Also checked by hand (not scripted - CSV, not JSON, so compared by
hash): the `/export` endpoint for each page applies the same pinning,
ignoring a spoofed `depot=WD-A` for a `stores_officer, X-Depot: WD-D`
identity.

Result: **pass**, no gaps found.
