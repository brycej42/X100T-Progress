# X100T milestone 31: handoff and M32 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties and andywot. Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused in M31; FujiMod's model semantics were read for comparison only.*

2026-11-19. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Read in this order

1. `X100T_M31_BASELINE.md`
2. `X100T_M31_FLASH_AUDIT.md`
3. `X100T_M31_REGISTER_AUDIT.md`
4. `X100T_M31_SCENARIO_TESTS.md`
5. `X100T_M31_POINTER_PROOF.md`
6. `X100T_M31_ABI_PROOF.md`
7. `X100T_M31_FEATURES.md`
8. TEST_RESULTS.md (M31 section)

## Verified in M31

| Gate | Result |
|---|---|
| 0 | `m30-end` 368/368; firmware hash and size; Jake's checkout `<private rev>`, 20 modified / 0 untracked; baseline 1,768 passed (not fully alone; disclosed) |
| 1 | 24-site ledger, one category each: 0 OVERLAP_RETAINED, 1 language bank, 1 font bank, 1 fixed other, 1 disabled table, 8 exact, 1 wrapper, **11 RUNTIME_UNKNOWN**. Metamorphic patches of a language row, a font row and a run-time destination are all flagged. The language bank **reloads on a language change** (always into the excluded bank) |
| 2 | 15 register writes, **all UNKNOWN**. The table loader 0x97dff4 is descriptor-driven. FujiMod's models read the decompressor's 0x3c as dimensions, and the still processor's address registers are not among the written offsets: corroboration, not proof |
| 3 | Edge photos (DR400 at ISO 1600; ISO 51,200 refused and rolled back whole; a hidden-film card) wrote **0 bytes** in the watched 0xaf000 of the candidate. Movie, eject, language and Wi-Fi are **NOT-EXERCISED** |
| 4 | 46 values: 1 bounded PROVEN_NON_POINTER_EXPLORED, 44 UNKNOWN, 1 UNSAFE_ESCAPE; two new negative tests |
| 5 | 1,028 held sites UNKNOWN; tail-call clobber negative test |
| 6 | 29 feature tests; hide-films float/bool ID defect fixed; recipe-EXIF segment limit exact (54 characters fit, 68 bytes refused); tracker 0 status changes |
| 7 | Regression **1,824 passed**, run alone (see TEST_RESULTS.md); `records/m31-end` |

## Corrections (continuing the M29 ledger)

| # | Earlier | Correction |
|---|---|---|
| 19 | M30 report and summary: "59" modeled NAND rows | The record has **64** (its own table sums to 64) |
| 20 | M30 brief: "35+7+3+5+14" | The 5 included the wrapper: 35 + 7 + 3 + 4 + 14 + 1 = 64 |
| 21 | M30 report: `0x449c4000` is physical `0x9c4000` | The model computes **`0x49c4000`**; still above the candidate |
| 22 | M31 brief: the language bank loads at boot only | It reloads on each language change (0x919bb8); same excluded range |
| 23 | M31 development: `--watch-ranges` shadowed `state()` | Fixed; guard test; failed runs kept |
| 24 | M31 development: the ISO 1600 run labeled "maximum ISO/DR" | Maximum DR only; ISO 51,200 run added |
| 25 | M30 hide-films page: membership accepted 13.0 and True | Exact ints only; test added |

## M32 priorities (ranked by safety impact)

1. **The 11 RUNTIME_UNKNOWN flash sites.** Find the function-pointer tables that reach the 5 functions with no direct caller. Model the `0x920974(3)` object and its `+4` field. Evaluate the 0x94d6ec/0x94e138 run-time callers.
2. **The 15 register writes.** Collect FujiMod observation notes and any datasheet-level evidence for the 0xfff1xxxx blocks, which have no model. They stay UNKNOWN without device evidence (OFFLINE-REQUIRED for proof).
3. **Scenarios.** Do a static characterization of the movie warp refusal before any model change. Add a checked SETUP > LANGUAGE input path and run it with the full-candidate watch (stock only). Model card eject without the supply drop only if FujiMod documents the door.
4. **The 44 UNKNOWN values.** Global store-to-load matching and indirect-call target sets.
5. **ABI.** Indirect target sets for 40 callees, `svc #0` call-through targets, and the 23 unexercised callees.
6. **Features.** Locate stock's EXIF writer, statically, for in-camera recipe EXIF. Port the hide-films page to the menu ABI in the emulator.

## Constraints (unchanged)

- No camera, USB, FF80 command, service mode, ROM or flash capture, SD boot media, DAT image or RAM payload.
- Jake's checkout is read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0 (attribute anything adapted).
- Records are immutable. Test counts come only from the runner.
