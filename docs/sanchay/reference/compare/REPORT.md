# Visual compare report

Per-screen comparison of our build vs `ref/`, at 1440x900. One row per
difference found; fixed differences are struck through with the commit
that fixed them. Screens not yet listed haven't had their P4 pass.

## 00 - Shell template

Ours: `00-shell-ours.png` (Home, since the shell template itself has no
content pane). Ref: `00-shell-ref.png`.

| Element | Ref | Ours (before) | Fix |
|---|---|---|---|
| Sidebar "Stores" tag | Sentence case | Forced uppercase (reused `ts-table-header`) | P3 commit `1f6d49e` - dedicated `ts-small` class |
| Exceptions nav count | Amber | Plain muted | `1f6d49e` - `countTone: "amber"` |
| Weekly run nav badge | "Mon" | Empty | `1f6d49e` - static `badge` field |
| Nav counts (Items/Depots/Proposals) | `2,840` (comma) | `2840` (no separator) | `1f6d49e` - `toLocaleString("en-IN")` |
| Data-is-current card | Two-column label/value | Single line `Label: value` | `1f6d49e` |
| Top bar left slot | "Home" breadcrumb | Search box (misplaced) | `66f1e77` - moved search to sidebar, added `Breadcrumb` |
| Sidebar, below logo | Search box | Missing (was in top bar) | `66f1e77` |

Remaining known gaps (not this phase, logged in REQUIREMENTS.md):
- "Last extract" value format (ref: "Today 02:10"; ours: raw ISO-ish
  date) - date/number formatting is Phase P8.
- Exact logo glyph and nav icons are Font Awesome equivalents, not
  Paper's original art (paper-desktop MCP unreachable - DECISIONS.md).
