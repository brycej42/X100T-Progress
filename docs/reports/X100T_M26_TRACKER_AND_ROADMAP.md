# X100T milestone 26: tracker and roadmap (Gate 5)

*X100T research and development by Bryce Joles. Feature names follow FujiMod by Jake Teton-Landis.*

2026-11-16.

- Tool: `reports/m26_tools/build_tracker_m26.py`.
- Input: `reports/m25-prov/fujimod_tracker_m25.json`, unchanged.
- Output: `reports/m26-prov/fujimod_tracker_m26.json`.
- Test: `test_m26_tracker_changes_no_status_and_adds_no_verified_offline`.

## Status changes: none

186 records. **0 status changes and no new VERIFIED_OFFLINE.**

M26 evidence makes no feature physically verified, and nothing reached the bar for a change. Counts are unchanged from M25:

| Snapshot | Counts |
|---|---|
| Current | VERIFIED_OFFLINE 3, UNKNOWN 23, EMULATOR_ONLY 10, BLOCKED_PHYSICAL 20, NOT_IMPLEMENTED 59 |
| Current features | NOT_IMPLEMENTED 53, EMULATOR_ONLY 3 |

## Evidence and notes added (9 entries)

| Feature | Status (unchanged) | M26 addition |
|---|---|---|
| `recipes` (legacy F22 and current F34) | EMULATOR_ONLY | Evidence: editor-written files recalled through C1–C7 in fresh emulator boots; film and DR reach stock with an allowed ISO; DR without a sufficient ISO is refused and rolled back to the stock slot (`X100T_M26_RECIPE_EDITOR_INTEGRATION.md`). |
| `recipe-exif` | NOT_IMPLEMENTED | Roadmap stub: host prototype `Recipe.exif_summary()` builds the description string. Writing it needs the stock X100T 1.11 EXIF writer path, which is not located. |
| `hide-films` | NOT_IMPLEMENTED | Roadmap stub: feasible offline. The emulator mod already adds films to the native picker (`film_menu.py`); hiding means filtering picker rows and the Q-menu list, then emulator tests per surface. |
| `menu-order` | NOT_IMPLEMENTED | Roadmap stub: needs the stock menu table layout (rows located by `menu_trace.py`) and a reorder hook. Regression risk to existing menu tests is high. |
| `date-folders` | NOT_IMPLEMENTED | Needs the stock DCF folder-name routine located on X100T, then a virtual-card emulator test. |
| `sd-volume-name` | NOT_IMPLEMENTED | Needs the stock FORMAT volume-label path. Emulator FORMAT already works on a virtual card. |

Each stub feature appears in both the legacy and the current snapshot where present; the IDs are in `m26_changes`.

## Roadmap stubs (offline only)

Each step is emulator-only. A tracker status changes only when that step's test lands.

1. **recipe-exif.**
   - Locate the stock EXIF ImageDescription/UserComment writer in the X100T 1.11 corpus.
   - Hook it with the recipe in effect.
   - Test: shoot at ISO below 2500 in the emulator, parse the JPEG, and compare against `Recipe.exif_summary()`.
2. **hide-films.**
   - Define a settings key, read by the mod, that lists the films to hide.
   - Filter the native picker and the Q menu.
   - Tests: hidden rows are absent from both surfaces; a recipe that names a hidden film still applies, or the decision is documented.
3. **menu-order.**
   - Study stock menu tables first.
   - Treat it as a feasibility decision, not an implementation, until the table and layout invariants are documented.
