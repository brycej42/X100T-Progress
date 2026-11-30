# X100T milestone 21: FujiMod current-tracker delta (Gate 9)

*X100T research and development by Bryce Joles.*

2026-11-12. The current upstream tracker as a SEPARATE versioned snapshot. **No camera.** Data: `reports/m21-prov/fujimod_tracker.json` (snapshot `current-upstream-115`).

## Two provenance tiers (kept distinct)

1. **Project-local verified** — `fujimod.json` (private source) in the repo lists **29 current FujiMod mods** (the legacy 28 + `raw-teleconverter`). This is verifiable in-repo.
2. **Reported upstream (not independently scraped)** — the M21 audit document reports the current public tracker as **15 static + 18 emulator + 13 camera + 62 FujiMod + 7 SD/install = 115 rows**, snapshot date 2026-11-12, plus new capabilities (raw-teleconverter, multipass curves, film grain, Color Chrome, halation, clarity, tone curve, zone focus, pixel map, software ND, OTA update). **These counts are recorded for tracking, NOT independently verified in this milestone** (a verbatim fujimod.com scrape is OFFLINE-REMAINING).

## Delta vs legacy

| Category | Legacy-71 | Current (reported) | Δ |
|---|---|---|---|
| static | 12 | 15 | +3 |
| emulator | 15 | 18 | +3 |
| camera | 11 | 13 | +2 |
| FujiMod features | 28 | 62 | +34 |
| SD/install | 5 | 7 | +2 |
| **total** | **71** | **115** | **+44** |

The reported upstream 62 FujiMod features exceed the 29 repo-local mods; the delta (≈33) is upstream features not present in this repo snapshot — **UNKNOWN / NOT_IMPLEMENTED for X100T** until individually evidenced.

## Policy

The legacy snapshot is never overwritten when upstream changes; a new tracker version is added. X70 completion is never X100T completion. No camera/FujiMod/SD-install row is marked complete from emulator evidence. (Public upstream itself lists X100T camera as "Needs an owner," FujiMod "Not yet," SD/install "Not yet," per the audit document.)
