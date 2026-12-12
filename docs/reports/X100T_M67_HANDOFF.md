# X100T M67 — handoff: shape and aspect, RAW development, active recipe

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Baseline: `records/m66-end` verified (`reports/m67-prov/baseline.txt`). Emulators only. No commits, no
pushes, no upstream contact, no camera.

## Results by class

| Class | Item | Evidence |
|---|---|---|
| **Independent, newly verified** | UNSELECT RECIPE, native, over a session-only active recipe | 7 approved-emulator runs (X100T_M67_ACTIVE_RECIPE.md) |
| **Independent, newly verified** | COMPARE WITH CURRENT, native, read only | 5 approved-emulator runs (X100T_M67_RECIPE_COMPARISON.md) |
| **Newly verified** | RAW CONVERSION geometry: always 4896 × 3264 for all 9 shot sizes | 9 experimental runs + control (X100T_M67_RAW_CONVERSION_GEOMETRY.md) |
| **Newly verified** | GRAIN, LIGHT LEAKS, FILM BORDERS applied in a conversion; DATE STAMP not applied (by design); OFF equal | experimental matrix (X100T_M67_RAW_CONVERSION_EFFECTS.md) |
| **Newly verified** | card film identity: AS SHOT follows the slot; explicit picks and duplicate names correct | 6 experimental runs (X100T_M67_CARD_FILM_IDENTITY.md) |
| **Partial** | HALATION, CLARITY not applied in a conversion; COLOR CHROME, FX BLUE not demonstrated; EXPIRED, NEGATIVE, MONOCHROMATIC COLOR, combined not written before the emulated auto power-off | X100T_M67_RAW_CONVERSION_EFFECTS.md |
| **Partial, open** | silent PROVIA on RAW CONVERSION's list when a card film's slot is emptied or unreadable | X100T_M67_CARD_FILM_IDENTITY.md §3 |
| **Blocked / investigation** | SHAPE AND ASPECT 65:24: capture contract not established | X100T_M67_SHAPE_ASPECT.md |
| **Deferred** | AUTO-UPDATE; Track E tone, NR and framing (no new evidence was gathered in M67) | below |
| **Integrated** | none new; fujimod a private upstream change already equivalent in the experimental tree | X100T_M67_UPSTREAM_RECONCILIATION.md |
| **Adapted** | none | |

## Code changes (all ours)

* **`mod/x100t_fx_recipes.c`:**
  * the active recipe: `active_file`, `active_set`, `fx_recipe_active_clear`, mirrored at x100t_fx_select words 48–51;
  * set by `fx_library_apply`, and cleared by `forget()`, `delete_remove_row` and UNSELECT;
  * `unselect_prepare` and `compare_prepare`, and their requests;
  * statuses −51 (not current) and −52 (busy);
  * the two rows listed after CREATIVE EFFECTS.
* **`mod/x100t_fx_settings.c` and `.h`:**
  * settings 0x40a (UNSELECT) and 0x40b (COMPARE) as actions;
  * `ACTION_UNSELECT` and `ACTION_COMPARE`;
  * five manage blocks (`MANAGE_ROWS`).
* **`mod/x100t_fx_profiles.c`:** a C1–C7 recall (not while editing) clears the active recipe.
* **`src/x100t_dev/fx_menu.py`:** `SELECT_ROWS` and the setting IDs. **`still_effects.py`:** the `x100t_fx_select` link
  symbol and `select_plan`. **`memory_layout.py`:** STATE + 0x1800 (0x200).
* **`experimental/m63_loader/run.py`:** `--save-on-supply-off` (opt-in; a flagged save after the emulated power-off).
* **Pre-change copies** (with SHA-256): `reports/m67-prov/pre-change/`.

## Tools and runs

* `reports/m67_tools/`:
  * `geometry.py`, `conv_matrix.py` and `card_identity.py` (experimental emulator);
  * `recipe_runs.py` (approved emulator);
  * `hunks.py`, `memory_accounting.py`, `inventory.py`, `integration_ledger.py` and `copy_experimental.py`.
* Experimental runs: `m59-experimental/m60/qual67` (geometry), `qual67m` (effects), `qual67d` (card identity).
  Copied to `reports/m67-prov/experimental/`; files of 1 MB or more are listed in `left-off-large.sha256`.
* Approved runs: `reports/custom-run/m67-r-*`.
* Checks: `reports/m67-prov/checks/`.

## Tests and dated corrections (2026-12-07; none weakened)

* **New:** `tests/test_m67_active_recipe.py` (6).
* **Host harness:** `tests/host/parser_host.c` defines `x100t_fx_select[128]`.
* **Corrected:**
  * `test_m66_setting_control`, `test_m57_settings`, `test_m64_recipe_update` (two tests) and `test_m65_native_menu`:
    the slot table's `A, A` at 0x40a/0x40b and the action enum and loop;
  * `test_m38_gates`: 12 M67 hunks generated from M66's sealed `x100t_fx_recipes.c`. The M37 pin still reproduces
    exactly.

## Track E (bounded)

No tone, NR or framing feature was added.

* Event 0x50 is the settings apply dispatcher (0x107df0c case 0x50; M66). It caches HIGHLIGHT, SHADOW and NR, and
  ignores FRAMING 0xe2.
* a private upstream change concerns aspect ratio and NR, not tone. It is not used (X70 offsets on the X100T).
* The next evidence is unchanged from M66: watch reads of 0x152f3f4, 0x152f420 and 0x152f424 during a development,
  and of 0xc97bb1 in live view.

## Memory

306,168 of 327,680 bytes; headroom 21,512 (−1,504). Spill is off and no region was added (X100T_M67_MEMORY_ACCOUNTING.md).

## Final regression and seal

See TEST_RESULTS.md, Milestone 67, and `records/m67-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
