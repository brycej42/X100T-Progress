# X100T M73 handoff — half-step tone qualification, command dial, NR words, recipe cursor

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Continues from the sealed M72 (`records/m72-end`). Emulator and host only. Record: `records/m73-end`. M74 not begun.

## 1. New native features

* **RECIPES opens on the active recipe** (plan-f): FujiMod's documented behavior, implemented independently through stock's setting-to-key translation (X100T_M73_RECIPE_IMPROVEMENTS.md). Read only; session only.

## 2. Newly qualified (experimental emulator)

* Half-step HIGHLIGHT / SHADOW TONE at DR AUTO, 200% and 400% (variants 1–3 = development DR), ISO 400–3200 and all 20 built-in films. 135 measured gain tables equal the definition; the other 2 measured runs are recorded harness defects (X100T_M73_TONE_QUALIFICATION.md).
* Q selection with the command dial: 11 runs, display = capture (X100T_M73_Q_FN_INTEGRATION.md).
* Recipes with half steps, integer-after-half clearing, older integer recipes, refusal of 1.25; C1–C7 recall clears the half.
* RAW+JPEG on plan-d: CFA identical across half steps and stock (X100T_M73_TONE_RAW_CONVERSION.md).
* CL burst with the mod: 15 frames, each pixel-identical to the single half-step shot (X100T_M73_MULTIFRAME_CAPTURE.md).
* Stock NOISE REDUCTION −2…+2 at ISO 200 / 800 / 3200: Levels 1–3 (X100T_M73_NOISE_REDUCTION.md).

## 3. Corrected implementation defects

* None in the tone path. plan-e (recipe cursor through the setting read) did not move the cursor; it is kept as a failed attempt and replaced by plan-f.

## 4. Corrected harness defects

* `test_m38_gates.py` source-history rewind did not know the M73 recipe hunk (final pass 1 failed on it); registered as an M73 correction.
* M72's B-11 was a harness gap: the experimental runner's `ROT` step and the X100T catalog's command dial already existed (X100T_M73_COMMAND_DIAL.md).
* Recipe navigation after a SHOOTING MENU 2 change (one tab fewer); monochrome films' row count (COLOR skipped); the three-row recipe list wrap; reruns of existing pilot names. Each failed run is kept and named (X100T_M73_TONE_QUALIFICATION.md).
* `measure.py --hl-row-was-shadow` measures the 15 misnavigated monochrome runs as SHADOW runs instead of discarding them.

## 5. Experimental emulator improvements

* None. Build 4 is unchanged; the approved emulator is unchanged.

## 6. Authorized integrations

* None copied. FujiMod's recipe and NR READMEs and the X70 corpus were read only.

## 7. Independent implementations

* The recipe cursor (`x100t_fx_action_value`, 120 bytes).

## 8. Original approximations

* The half-step definition (M72) is unchanged; it is not FujiMod mathematics.

## 9. Partial

* Half-step persistence across a cold boot (restored, but in effect only with its anchor; the emulator does not keep stock settings across boots).
* Keys 200–224: narrowed to the live-view path at S-press; one plan-c / plan-d RAW difference is unexplained (X100T_M73_TONE_TABLE_VARIANTS.md).
* Cross-body: one verified semantic match (X70 `FUN_0109c814`), five probable (X100T_M73_EXR2_RECONCILIATION.md).

## 10. Blocked / deferred

* NR named modes and Level 4: spatial filter unmodeled (B-02).
* RAW CONVERSION fractional selection: feasible in outline, not traced (B-12).
* Card films with half steps, variant 0, extended ISO: not tested.
* COLOR beyond ±2, Fn paths, native recipe naming, missing card-film warning, AUTO-UPDATE: unchanged.
* Physical: NO SAFE REGION VERIFIED (B-01).

## 11. Half-step compatibility matrix

`X100T_DETAILED_CAPABILITY_MATRIX.md` (generated from `reports/m73_tools/half_step_aspects.json`): native menu, mathematics, firmware configuration, gain table, pixels, films (20), ISO (200–3200), DR (100 / AUTO / 200 / 400), variants (1–3), recipes, C1–C7 and Q are VERIFIED in the emulator; persistence PARTIAL; RAW+JPEG VERIFIED; RAW CONVERSION NOT IMPLEMENTED; FujiMod equivalence NOT CLAIMED; physical NOT AUTHORIZED.

## 12. Summary by area

| Area | M73 state |
|---|---|
| Film | 20 built-in films verified; card films untested |
| ISO / DR / variants | 200–3200; 100 / AUTO / 200 / 400; variants 1–3 |
| Q / command dial | dial selection verified; label clipping cosmetic |
| Recipes | half steps, old recipes, refusal, cursor on active recipe |
| Persistence | FXSETS half restored; stock anchor not kept by the emulator |
| RAW CONVERSION | develops the RAF integer (B-12) |
| NR | stock Levels 1–3; named modes not built; Level 4 blocked |
| Memory | image 308,284 B, headroom 19,396 B (+128 B); nothing reclaimed |
| Identifiers | no new setting, state block, film or persistent identifier |
| Inventory | 65 entries: 14 verified, 9 partial, 3 host only, 15 blocked, 24 not implemented (unchanged); community candidates 13 |
| Regression | final 3,458 passed, 0 failed, 0 skipped, 0 input mutations of 56,275; 78 handled faults (M72 79: one fewer in one stock-boot test), 0 correction activations; pass 1 had 1 failed source-history test, corrected and kept (TEST_RESULTS.md) |
| Protected assets | P12, 0xBE0748, the M63 loader and its 9 tests, the Rust tests, every installer and loader check, `memory_layout.py`, spill disabled: unchanged |
| Snapshot | `records/m73-end`; m69–m72 verified |

## Final plan

`reports/m73-prov/plan-f`: image 308,284 bytes (`d47511d1…58bb`), build `reports/grain-arm/build/11640`. `x100t_fx_tone` at 0x5debf8 (moved from 0x5deb78), `x100t_fx_action_value` at 0x5a8010.

## Tools (`reports/m73_tools/`)

`runs.py` (groups dr, iso, films, monohl, raw, q, settings, settings2, cursor, cursorf, planf, nr, multi), `measure.py`, `keymap.py`, `key_consumers.py`, `makernote.py`, `match_keys.py`, inventory, capability (+ `blockers.json`, `half_step_aspects.json`), integration ledger, experimental copy, post-regression, `write_end_record.py`.

## Facts to keep

* Key = cfg[T[(code − 1) × 6 + variant]] with cfg at *(0xBE0748) = 0x42068000 at runtime; variant = development DR (100/AUTO → 1, 200 → 2, 400 → 3).
* ASTIA and both PRO Neg. use keys 100–199.
* Monochrome films dim and skip COLOR in SHOOTING MENU 2: HIGHLIGHT TONE is two rows below the first.
* The menu reopens on the last-changed row; after applying a recipe it reopens on RECIPES.
* `ROT:command_dial:-1` raises a Q tone tile by one step.
* Stock places a list's cursor from the setting-to-key translation, not the setting read.
* NR changes only FFF44010 / 14 and FFF44300 bit 16; the second wide color pass (FFF44638 bit 0) turns on at ISO 3200.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
