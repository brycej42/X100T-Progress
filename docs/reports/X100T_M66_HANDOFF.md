# X100T M66 handoff: RAW CONVERSION card films, WB SHIFT and effects; recipe SETTING CONTROL; memory; framing trace

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Record: `records/m66-end`. Recommendation B is kept: continue in the emulators; no camera.

## 1. Completed features

| Feature | Provenance class | Evidence |
|---|---|---|
| **Card films in RAW CONVERSION** (picker rows after the twenty built-in films; AS SHOT of a card shot develops its slot's film) | **native camera feature, experimental-emulator verified**; approved emulator NOT EXERCISED (it refuses the screen). Original work | 7 of 7, each pixel-identical to the camera's shot of that card film (`X100T_M66_CARD_FILM_RAW_CONVERSION.md`) |
| **WB SHIFT in RAW CONVERSION** on stock, added and monochrome films | **stock behavior, experimental-emulator verified**; no code needed | 24 of 24 on the final plan; MakerNote 0x100a = shift × 20; ACROS stays monochrome (`X100T_M66_CARD_FILM_RAW_CONVERSION.md` §2) |
| **Mod effects in RAW CONVERSION** (one pass per conversion, live settings, developed film; DATE STAMP not applied) | **native camera feature, experimental-emulator verified**. Original pass; Taylor Chapman's engines unmodified | 4 of 4 (`X100T_M66_RAW_CONVERSION_EFFECTS.md`) |
| **SETTING CONTROL** (eight effect groups, FROM CUSTOM SETTING or GLOBAL) | **native camera feature, approved-emulator verified**. Original, from FujiMod's public manual | 9 of 9 approved-emulator runs, host 2 of 2 (`X100T_M66_RECIPE_SETTING_CONTROL.md`) |
| The 1,024-byte .bss discrepancy | **resolved**: M64's report overstated its .bss; every image size was right | `X100T_M66_MEMORY_ACCOUNTING.md` §2 |
| Extended HIGHLIGHT/SHADOW, NR modes, SMOOTH SKIN | **not implemented** (evidence-gated; the stock contract is not established) | `X100T_M66_EXTENDED_TONE.md`, `X100T_M66_NOISE_REDUCTION.md` |
| UNSELECT, COMPARE WITH CURRENT | **not implemented**: no current-recipe selection exists | `X100T_M66_RECIPE_MANAGEMENT.md` |
| AUTO-UPDATE CURRENT | **deferred** (allowed by the brief); not silently enabled | `X100T_M66_RECIPE_MANAGEMENT.md` |
| Framing "event 0x50" | **traced (static)**: it is the setting apply dispatcher, which ignores FRAMING | §3 |
| GOLDEN RATIO | **not added**: the stock drawing path is not established | §3 |

None is verified on a camera.

## 2. Capacities after M66

| Resource | Value |
|---|---|
| Image | 304,664 of 327,680 bytes (M65: 303,500); headroom 23,016 |
| Mod state | 48,456 bytes, unchanged; no new block |
| Settings format 3 | 512 bytes, unchanged; `policies` uses 4 of the 60 reserved bytes |
| Values per set | 20 of 32 |
| Live values | 28 of 32 (24–31 policies) |
| Mod setting IDs | 0x401–0x409 used; 86 of 95 free |
| Native pages | 9 of 13 (0x2c added); 4 spare |
| Icon bitmaps | none added |
| Films | RAW CONVERSION: 11 stock + 9 added + up to 16 card films |

## 3. Track E: what "event 0x50" is (static, firmware 1.11)

- **The call:** after a setting is stored through 0x8a090c(setting, value), 0x1084c08 calls 0x107df0c(0x50, setting).
- **0x107df0c is a dispatcher on r0, not an event post.** Its case 0x50 (0x107e100) reads only these settings through 0x8a092c and caches them:

  | Setting | Meaning | Cache |
  |---|---|---|
  | 0x16c | WB | 0x152f428 |
  | 0x16d | kelvin | 0x152f444 |
  | 0x16e | NR | 0x152f424 |
  | 0x193 | film | 0x152f454 |
  | 0x199 | DR | 0x152f3ec |
  | 0x1a4 | color | 0x152f3e8 |
  | 0x1a5 | sharpness | 0x152f3fc |
  | 0x1a6 | highlight | 0x152f3f4 |
  | 0x1a7 | shadow | 0x152f420 |
  | 0x1ce | — | several |

- **For any other ID it returns,** FRAMING 0xe2 included.
- **A scan of all 195 sites that load the constant 0xe2 as the first argument** found one settings access: 0x1075b1c → 0x8a090c, storing the unset sentinel 0x1affffff in a batch. No getter 0x8a092c is called with an immediate 0xe2.
- **Conclusion:** the stored guideline choice (0xc97bb1, set 0) is not read through the settings API by immediate. Its reader, if any, reads the set block directly or takes the ID from a table.
- **Next step:** a runtime read watch on 0xc97bb1 while live view draws. M67 item 1.
- **GOLDEN RATIO** is not added.
- **Outputs:** `reports/m66-prov/trace/dis-107df0c.txt`, `dis-107e100.txt` (disassembly of the call site, the dispatcher and its case 0x50) and `scan-e2.txt` (the 195 sites).

The same cache is the entry point for Track B: the HIGHLIGHT, SHADOW and NR consumers read 0x152f3f4, 0x152f420 and 0x152f424.

## 4. Final plan (`reports/m66-prov/plan-final`)

`plan.json` code 304,664 bytes; blob `a726c7b5…a065`; build `m66-final`, fx.bin `627ef897…0a76`. It differs from plan-a3 only in install data: the SETTING CONTROL row text placed by the measured extents. The code size is the same.

Every experimental matrix was rerun on plan-final (`m59-experimental/m60/qual66f`, `qual66fw`; copied to `reports/m66-prov/experimental/`):

| Matrix | plan-final | Earlier plan |
|---|---|---|
| Card films (`checks/card-raw-final.json`) | **7 of 7** | 7 of 7 (plan-a1 and plan-a3) |
| Conversion effects (`checks/conv-effects-final.json`) | **4 of 4**, results identical to plan-a3 | 4 of 4 (plan-a3) |
| WB SHIFT (`checks/wb-shift-final.json`, spaced presses) | **24 of 24** | 23 of 24 on plan-a3 and on plan-final with back-to-back presses: a held DOWN repeated once on the grid, so the MakerNote recorded B−4 |

SETTING CONTROL ran in the approved emulator (9 of 9), and each run built the mod from its then-current sources. The changes after the earliest of those runs do not touch the policy, recall, save, apply or update paths: the card AS SHOT, the conversion pass, the row label placement (measured by `m66-c-page`) and a comment. The final regression covers the final sources.

## 5. Baseline and seals

- `records/m65-end` verified: 4,545 entries, 0 mismatches, `sources.sha256` `95e2107a…f124`.
- 363 historical record files unchanged (48 record directories, m19–m65); `reports/m66-prov/baseline.txt`.
- Firmware `8c84b29e…3dd3d` (53,086,984 bytes), approved emulator `bd5b709e…`, runtime correction `1df1d8e8…`: verified and unchanged.

## 6. Final regression (`reports/m66-prov/final/`)

- **3,369 passed, 0 failed, 0 skipped**, in 810.01 s. Run alone, with no edits during it.
- 0 input mutations of 16,028; the 4 differences are the run's own output files (`freeze-compare.txt`).
- **Faults** (`faults.txt`, `post.txt`):
  - 79 handled Unicorn reports (code-buffer commits), at the same three sites and with the same per-test counts as M65;
  - 0 correction activations: no report outside those sites;
  - 0 unexpected or fatal faults.
- Integrity OK: firmware, approved emulator, both FujiMod trees.
- Jake's checkout: HEAD `<private rev>`, status identical to `records/m65-end`.
- Taylor's 27 files are unchanged.
- **Tests:** the suite grew by 20 (3,349 → 3,369); 19 of them are the two new M66 files (11 + 8).

**A first final run is kept as `reports/m66-prov/final-pass1`:** 4 failed, 3,365 passed, 0 input mutations. Four older source checks did not know M66's intended changes. Each got an exact, dated M66 correction; none was weakened.
- `test_custom_settings`: `policies` takes 4 of the 60 reserved bytes; still one 512-byte sector.
- `test_m33_features`: the base-row hiding condition with `CARD_TABLE_KEYS_NOT_FILMS`.
- `test_m38_gates`: 13 M66 hunks, generated from M65's sealed `x100t_fx_recipes.c` (`reports/m66_tools/hunks.py`), undone before the earlier milestones'. The M37 pin still reproduces exactly.
- `test_m58_negative`: CREATIVE EFFECTS + SETTING CONTROL.

The whole suite was then rerun.

**Outside the suite:**
- loader tests: 9 passed (`reports/m66-prov/loader-tests.log`);
- Rust control tests in `m59-experimental/m60/src`: 9 passed (`rust-tests.log`).

**Focused:** M66 and affected files, 357 passed (`focus-5.log`).

## 7. Inventory and ledger

- **Inventory** (`reports/m66_tools/inventory.py` → `reports/m66-prov/feature_inventory.generated.json`): **14 EV / 8 EP / 3 HO / 15 BLOCKED / 25 NI**, 65 entries. No class changed.
- **Inventory notes updated:**
  - Card films;
  - GRAIN EFFECT;
  - Extended tone;
  - NOISE REDUCTION modes;
  - RAW CONVERSION additions;
  - the recipe library (SETTING CONTROL);
  - AUTO-UPDATE;
  - FRAMING GUIDELINE.
- **Ledger** (`reports/m66_tools/integration_ledger.py`): 78 records. Only these change: INV-06, INV-09, INV-18, INV-20, INV-23, INV-27, INV-34, M61-A-07 (approach D, our own implementation) and M61-B-01.
- **Community candidates:** the 13 are unchanged.
- **Adaptation:** none new. The M66 row in `X100T_ADAPTATION_LEDGER.md` records original work. Ties' a private upstream change and a private upstream change were not used.

## 8. Changes since M65

**Mod:**
- `x100t_fx_settings.c` and `.h`: policies; the 32-word `x100t_fx_values`; the slot table's policy entries; card films in `x100t_raw_commit`, `_key` and `_tag`.
- `x100t_fx_profiles.c`: `publish_owned`, `store_owned`.
- `x100t_fx_recipes.c`: `CARD_TEXTS` 8; `CARD_TABLE_KEYS_NOT_FILMS`; GLOBAL kept in apply and UPDATE RECIPE (`serialize_titled`, update word 52).
- `x100t_still_effects.c`: the conversion pass.
- `x100t_still_entry.S`: the conversion mark.

**Host:**
- `fx_menu.py`: SETTING CONTROL page (group 0x2c), card rows on the conversion picker, `value_row` row labels;
- `film_menu.py`: 8 card texts, refusal above that;
- `fx_value_extents.json`: CUSTOM 630, GLOBAL 628.

**Tests:**
- new: `tests/test_m66_setting_control.py`, `tests/test_m66_raw_conversion.py`;
- host harnesses: `settings_host.c` (`policy`, `FX_HOST_POLICIES`), `raw_host.c` (`valid`);
- dated M66 corrections, none weakened: `test_m65_native_menu`, `test_m65_raw_conversion`, `test_m64_mono_color`, `test_m64_recipe_update`, `test_m57_settings`, `test_m56_borders`, `test_m46_menu_architecture`.

**Experimental runner:** `experimental/m63_loader/run.py` `--card-file CARD=LOCAL`.

**Reports:**
- `reports/m66_tools/`;
- `reports/m66-prov/` (plans, checks, experimental copy, final);
- `X100T_M66_*.md` (9);
- the standing docs.

**Unchanged:**
- the approved emulator, the runtime correction, firmware;
- experimental build 4; both FujiMod trees;
- Jake's checkout, Taylor's files, the publication workspace;
- every seal.

**Not done:**
- no commit or push;
- no external communication;
- no Focalized UI;
- no spill;
- no physical camera execution.

## 9. Next (`X100T_NEXT_MILESTONE.md`)

1. The live-view reader of the framing choice; then GOLDEN RATIO.
2. The tone and NR consumers of the 0x107df0c cache.
3. RAW CONVERSION in the approved emulator.
4. A current recipe: UNSELECT, COMPARE, AUTO-UPDATE.
5. Conversion sizes and per-conversion rows.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
