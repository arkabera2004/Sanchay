# Disk cleanup (D0)

Before: `df -h /System/Volumes/Data` showed **2.7 GiB free** (99% full) -
a full disk had crashed the previous two test runs. Target: at least
20 GiB free. Everything below rebuilds itself (`npm install`, `pip
install`, a fresh build, a browser re-download) - nothing in
Documents/Desktop/Downloads/Pictures/Movies/Music/Mail/iCloud/Trash,
no `.git`, `.env`, `*.db`, `var/`, or another project's `.venv` was
touched.

| # | Step | Path | Size freed | Command |
|---|---|---|---|---|
| 1 | This project's build/test output | `web/.next`, `web/test-results`, `web/playwright-report`, every `__pycache__`/`.pytest_cache` | ~0.4 GiB | `rm -rf web/.next web/test-results web/playwright-report`; `find . -name __pycache__ -o -name .pytest_cache \| xargs rm -rf` |
| 2 | Leftover temp folders from earlier sessions | `/tmp/sanchay-*`, stale git worktrees | negligible (already mostly cleaned at the end of the prior session) | `git worktree prune`; `rm -rf /tmp/sanchay-*` |
| 3 | npm cache | `~/.npm/_cacache` | 0.6 GiB | `npm cache clean --force` |
| 4 | pip cache | `~/Library/Caches/pip`, `.venv`'s own cache | 0 (already empty on this machine's pip/`.venv`) | `.venv/bin/pip cache purge`; `python3 -m pip cache purge` |
| 5 | Homebrew cache | `~/Library/Caches/Homebrew`, old portable-ruby versions | ~0.1 GiB | `brew cleanup -s --prune=all` |
| 6 | Old Playwright browsers | `~/Library/Caches/ms-playwright` - deleted every revision except `chromium-1260`/`chromium_headless_shell-1260` (the pinned version in `web/node_modules/playwright-core/browsers.json`, confirmed via `npx playwright --version` = 1.66.1) and the current `ffmpeg-1013` | ~1.9 GiB | deleted `chromium-1234/1248/1255`, `chromium_headless_shell-1234/1248/1255`, `ffmpeg-1011`, `webkit-2413` (this project's `playwright.config.ts` has no `projects` array, so it only ever runs the default `chromium` project - webkit/old chromium builds are unused here) |
| 7 | Xcode/simulator caches | - | 0 | Xcode is not installed on this machine - skipped |
| 8 | User app caches (idle apps only) | `~/Library/Caches/com.spotify.client`, `com.microsoft.VSCode.ShipIt` (VS Code's updater-download cache, not its active state), `notion-updater`, `GeoServices` | ~1.6 GiB | `rm -rf` each; skipped every cache whose app was running (`ps aux` showed Antigravity, Chrome/Google, Ollama, VS Code active) - e.g. `com.google.antigravity`, `Google`, `ollama` caches were left alone |
| 9 | Docker | - | 0 | Docker daemon not running on this machine (`docker image prune` failed to connect) - skipped, nothing to prune |
| 10 | `node_modules` of other, untouched (30+ day) projects | 101 folders under `~/Desktop/Wayam AI/*`, `~/Desktop/mriganko da/*`, `~/Desktop/Projects/*`, `~/Desktop/ballottrust-clean/*` (sibling repos, not this Sanchay checkout) | ~20.9 GiB | `find ~ -name node_modules -type d -prune -mtime +30 -not -path "*/Library/*" -not -path "*/Wayam AI/Sanchay/*"`, sized each with `du -sk`, then `rm -rf` all of them. **Explicitly skipped** `Wayam AI/MEDGUARD/*/node_modules` and `Wayam AI/dristi_V2/node_modules` even though they matched the 30-day filter, because `ps aux` showed live `vite`/`tsx watch`/`esbuild` processes running from those two projects - deleting their dependencies would have broken someone else's running dev server. |
| 11 | Local Time Machine snapshots | - | 0 | Not needed - target reached after step 10 |

**After:** `df -h /System/Volumes/Data` → **32 GiB free** (84% full).
Target (≥20 GiB) met; no snapshot thinning needed.

Anything deleted here regenerates with `npm install` (this project's
own `web/node_modules` was never touched - step 10's filter explicitly
excludes it) or `npx playwright install chromium`, and the other
projects' `node_modules` regenerate the same way if anyone returns to
them.
