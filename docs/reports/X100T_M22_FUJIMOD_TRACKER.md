# X100T milestone 22: FujiMod tracker database

*X100T research and development by Bryce Joles.*

2026-11-12. Versioned snapshots with a LIVE upstream fetch. **No camera.** DB: `reports/m22-prov/fujimod_tracker.json`; snapshots `reports/m22-tools/fujimod_checker/{legacy-71.json, current-115-2026-11-12.json}`; raw fetch `fujimod_x100t_111_fetch_2026-11-12.json`.

## Fetch (Gate 4)

`https://fujimod.com/` was fetched 2026-11-12 (HTTP 200, 123,632 chars; page banner "website updated 2026-11-12"). **Provenance, stated honestly:** the X100T 1.11 block fell in the portion the fetch agent summarized (the verbatim window was the first ~40k chars), so the task text is the fetch agent's faithful extraction of the page body, **not byte-verbatim raw HTML**. Counts and names are reported as fetched. The raw-fetch JSON is stored for reproducibility.

## X100T 1.11 upstream status (fetched)

| Category | Upstream | Items |
|---|---|---|
| Static analysis | **6 of 15** | 15 tasks |
| Emulator | **4 of 18** | 18 tasks |
| Camera | **Needs an owner** | 13 tasks |
| FujiMod | **Not yet** | 62 items (6 build + 56 features) |
| SD card & install | **Not yet** | 7 tasks |
| **Total** | | **115** |

Upstream itself marks every X100T camera/FujiMod/SD item incomplete — so **no X100T row is upstream-complete**, independent of our offline work.

## Two snapshots preserved

- **legacy-x70-71** — the user-requested X70 checklist (from the M21 audit document), unchanged.
- **current-upstream-115-2026-11-12** — the fetched live list, classified for X100T.

Neither overwrites the other; future upstream changes get a new dated version. An X70 pass is never an X100T pass.

## X100T classification of the 56 current features

| Status | Count | Examples |
|---|---|---|
| EMULATOR_ONLY | 3 | film-sims, card-films, recipes (project emulator evidence) |
| NOT_IMPLEMENTED | 53 | aspect-ratio, film-editor, film-grain, color-chrome, halation, clarity, tone-curve, zone-focus, pixel-map, software-nd, ota-update, … |
| VERIFIED_OFFLINE | 0 | — |

Sample entry (`film-editor`): applies Yes; status NOT_IMPLEMENTED; evidence "no X100T-specific proof; upstream marks X100T FujiMod Not yet"; blocker lib/menu port + verified code region. New upstream features absent from our 29 repo-local mods (multipass-curves, light-leaks, film-borders, tone-steps, d-range-priority, menu-animations, focalized-ui, recipe-exif, hide-films, disposable, date-stamp, digital-focal-length, hud-layout, menu-order, internal-data-backup, startup-shutdown-screen, hardware-divide, live-view-speedups) are all NOT_IMPLEMENTED for X100T.
