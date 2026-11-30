# X100T milestone 36: handoff, corrections and M37 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (FujiMod #378/#379) and andywot. X30 warp work upstream by frogboy33b. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused, built or copied.*

2026-11-19.

## Reports

- `X100T_M36_BASELINE.md`
- `X100T_M36_WIFI_DEPENDENCIES.md`
- `X100T_M36_WIFI_DECISION.md`
- `X100T_M36_INPUT_AND_PICKERS.md`
- `X100T_M36_FEATURE_REGRESSION.md`
- `X100T_M36_MOVIE_AND_SAFETY.md`

## Answers to the brief's final-report items

1. **Tests:** **1,995 passed, 0 failed, 0 skipped** (980 replay, 831 host, 128 static, 56 boot; 295.11 s, run alone, 2,008 files frozen).
2. **The M35 provenance exception:** 493/494 verify. The only mismatch is `X100T_NEXT_MILESTONE.md` (sealed `c2714c4f…`, now `e69584af…`), exactly as disclosed in `records/m35-end/historical-writes.md`. The record was not altered or resealed. Evidence: `reports/m36-prov/m35_provenance.json`.
3. **Wi-Fi dependencies:**
   - #378 (`2ed87ded`) and #379 (`e8a9178b`) are open, unchanged, on different branches; verified 2026-11-20T01:21:54Z.
   - The MT5931 reply support is **`4ccdaf0582`** (Jake Teton-Landis, 2026-11-05). It is 247 commits after our pin and **in the PRs' base**, not in their diffs.
   - #379 needs `nightly-2026-10-10`. No independent toolchain exists, and Jake's has only 1.99.1.
4. **Was a Wi-Fi experiment run?** No: BLOCKED (Option A).
5. **Did the emulated firmware receive a Wi-Fi button event?** No. The stock transport has no input for `WLAN` or `KEY_FUNCTION`.
6. **Did a valid MT5931 capability exchange occur?** No.
7. **Fn and custom pickers:** **both EXERCISED** through bound controls (Fn1 = `KEY_FUNCTION3` assigned to FILM SIMULATION; the C1 edit page).
8. **Dial:** two firmware events per emulator detent. A fix needs the native encoder (protected FujiMod) and physical evidence. No change.
9. **Recipe, card film and EXIF:** all preserved. The card-film recipe recalls completely, survives a restart, gives an identical JPEG, and its EXIF is metadata-only and idempotent. The refusal tests pass.
10. **Movie:** **NOT-EXERCISED.** Warp 0x30 = (4, 4) and 0x48 = (992, 992) are mapped to their firmware fields. The 0x60 table is flat 1.0. Upstream relaxed the rule (`ba7e34a812`, identity pass-through); we did not. A second movie-path refusal ("scaler zero-chroma") was seen via Fn1.
11. **RAM and safety:**
    - F16 ends exactly at 0x4D0000.
    - Assumption A strengthened statically: no constant-address store into the section-table entries.
    - Assumption C: the reader submits one request; the block advance is in the driver.
    - Unchanged: 10 UNKNOWN flash sites; 15 UNKNOWN register writes; DMA maps reaching the candidate; values 1/44/1; 1,028 held ABI sites; 301 AAPCS-conditional sites unproven.
12. **Files modified:** listed below.
13. **Integrity:** see Gate 7 (`records/m36-end`).
14. **M37 priorities:** below.

## Files modified in M36

| File | Purpose |
|---|---|
| `mod/x100t_fx_recipes.c` | `also_keep`, `fx_film_rows_follow_slot()`; `fx_film_rows_follow()` and `forget()` reset `also_keep` |
| `mod/x100t_fx_profiles.c` | call `fx_film_rows_follow_slot` at edit entry and on closes while editing |
| `mod/x100t_fx_settings.h` | declaration |
| `tests/test_m36_gates.py`, `tests/test_m36_scenarios.py`, `tests/conftest.py` | M36 tests and registration |
| `reports/m36_tools/build_tracker_m36.py`, `write_end_record.py` | tracker and record |
| `X100T_M36_*.md`, standing docs | reports |

Pre-change copies of the three mod files are in `reports/m36-prov/*.m35`. No host module changed.

## Corrections

| # | Earlier claim | Correction |
|---|---|---|
| 53 | M35: the PRs alone lack the model support | Refined: the support is in **`4ccdaf0582`**, an ancestor of the PRs' base, so the PR **branches** contain it while their **diffs** do not |
| 54 | M35 brief: "nonzero random reply allowed" | In upstream code any 20 bytes pass (the type fixes the length; the content is not validated). That says nothing about the real chip |
| 55 | M35: Fn and custom pickers "no checked route" | Both have routes through bound controls (Fn1 = `KEY_FUNCTION3`; the C1 edit page) |
| 56 | M33–M35: rows follow "the film the camera is set to" | Not enough inside a C1–C7 edit: the custom picker follows the slot's stored film. Fixed in M36 |
| 57 | M34–M35: the movie refusal has no known register meaning | The fields are mapped (descriptor fields, widths, range checks, a default initializer equal to the model's accepted values); the meaning is still unknown. Upstream calls it a likely radial remap |
| 58 | M35 Wi-Fi audit, option 1: "copy the toolchain (1.36 GB), and build" | Not sufficient: #379 pins only `nightly-2026-10-10`, and Jake's toolchain has only `1.99.1` |

## M37 plan (ranked)

1. **Measurable emulator work:** drive the custom picker's OK path for a hidden stored film (save the slot, recall it, confirm the film and the rows), and the Fn picker under recipes. These are tests of the M36 fix, not new fixes.
2. **Section table, assumption A:** bound computed-pointer stores into [0x8A0040, 0x8A016C) with the strict witness checker over all stores whose base is derived from the 0x8A0000 pointer word (`0x920958`, the boot paths).
3. **F03 and the other 9 UNKNOWN flash sites:** indirect targets in `0x951ffc` and `0x42190`.
4. **Movie, statically:** trace who fills `param+0x20/+0x24` and `+0x58/+0x5A` (the values 4 and 992) and whether they depend on mode, then document. No model change.
5. **Wi-Fi: not another spike.** It needs, from you:
   - an isolated directory outside the workspace;
   - authorization to download FujiMod at a named commit, with its size stated first;
   - authorization to install `nightly-2026-10-10` there;
   - crates.io access for that tree's `Cargo.lock`.
   The acceptance tests are in `X100T_M36_WIFI_DECISION.md`.

## Constraints (unchanged)

- No camera, USB, FF80 command, service or updater path, SD boot media, DAT image or physical firmware output.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
