# X100T milestone 21: FujiMod legacy-71 tracker (Gate 9)

*X100T research and development by Bryce Joles.*

2026-11-12. The user-requested 71-item X70 checklist as a versioned X100T verification template. **An X70 pass is NEVER an X100T pass.** **No camera.** Data: `reports/m21-prov/fujimod_tracker.json` (snapshot `legacy-x70-71`).

## Categories (12 static + 15 emulator + 11 camera + 28 feature + 5 distribution = 71)

Source text is the X70 tracker snapshot provided in the M21 audit document (user-reported). Four upstream build/meta bullets (= 75 visible) are excluded from the 71 the user asked to track.

## X100T status rollup (nothing VERIFIED_OFFLINE)

| Status | Count |
|---|---|
| EMULATOR_ONLY | 3 (film-sims, card-films, recipes) |
| NOT_IMPLEMENTED | 24 |
| UNKNOWN | 24 |
| BLOCKED_PHYSICAL | 19 |
| N/A | 1 (S12 X70 boot-ROM dump — not transferable to X100T) |
| VERIFIED_OFFLINE | **0** |

- **Static (S01–S12):** 11 UNKNOWN + 1 N/A. Located-in-firmware evidence from M13–M20 exists for some (updater primitives, SD controller) but none is checked off as a completed X100T checkpoint without its own acceptance test.
- **Emulator (E01–E15):** 13 UNKNOWN + E14/E15 BLOCKED_PHYSICAL (an emulator SD/updater result cannot satisfy a camera row).
- **Camera (C01–C11):** all BLOCKED_PHYSICAL.
- **Features (F01–F28):** 3 EMULATOR_ONLY (film-sims/card-films/recipes, with M-series emulator evidence), 25 NOT_IMPLEMENTED. Film-editor is NOT_IMPLEMENTED (blocked on lib/menu port + verified region) — a related subsystem existing does not imply the feature.
- **Distribution (D01–D05):** all BLOCKED_PHYSICAL.

Every EMULATOR_ONLY row needs per-feature X100T-specific qualification to reach VERIFIED_OFFLINE; none is promoted from an X70 pass.
