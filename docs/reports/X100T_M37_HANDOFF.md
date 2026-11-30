# X100T milestone 37: handoff, corrections and M38 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (FujiMod #378/#379) and andywot. X30 warp work upstream by frogboy33b. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused, built or copied.*

2026-11-21.

## Reports

- `X100T_M37_BASELINE.md` (Gate 0)
- `X100T_M37_PICKER_CONFIRMATION.md` (Gate 1)
- `X100T_M37_SECTION_TABLE.md` (Gate 2)
- `X100T_M37_FLASH_SITES.md` (Gate 3)
- `X100T_M37_MOVIE.md` (Gate 4)
- `X100T_M37_FEATURE_REGRESSION.md` (Gate 5)
- `X100T_M37_SAFETY.md` (Gate 7)

## Answers to the brief's final-report items

1. **Tests:** **2,039 passed, 0 failed, 0 skipped**, exit 0, 309.90 s, 2026-11-21 01:54:17 → 01:59:30 −06:00, run alone in the foreground (`reports/m37-prov/final/`).
   - Tiers: **1,006 replay, 849 host, 128 static, 56 boot**.
   - Freeze: 2,111 input files, **0 differences** outside the run's own output directory. The raw comparison shows 3 differences, all files the run itself wrote into `reports/m37-prov/final/`, which is inside the freeze scope. `freeze-compare.txt` records both numbers.
   - Baseline: 1,995 passed (`X100T_M37_BASELINE.md`). **New tests: +44** (`test_m37_gates.py` host 18; `test_m37_scenarios.py` replay 26).
2. **Records:** `m36-end` 515/515 verify. `m35-end` has 12 mismatches, all accounted for: the disclosed post-seal `X100T_NEXT_MILESTONE.md`, plus 11 files M36 changed, whose current bytes equal `m36-end` (`reports/m37-prov/records_check.json`). Neither record was altered or resealed.
3. **Custom picker (Gate 1):** the state variables were found in stock's profile storage (live film 0xC97BDB; slot k at 0xC98A3E + 0x100k).
   - OK or Cancel on a hidden stored film never changes the slot.
   - A change commits only at OK in stock's "CUSTOM n SET OK?" dialog.
   - Recall applies the stored film and its row follows.
   - The slot reaches NAND at commit; the live film only at a clean power-off.
   - A hidden card film (202) stored in C7 survives a restart and recalls.
   - All-hidden keeps only the relevant rows; no-hidden gives the full stock list. Rows stay in stock order without duplicates, and all four pickers carry identical rows.
4. **New defect, not fixed (your decision):** the EDIT/SAVE slot list shows a hidden stored film (C1 Velvia) with the **PROVIA** icon. The data is intact; only the label is wrong. The options are in `X100T_M37_PICKER_CONFIRMATION.md`.
5. **Emulator crash, not fixed:** the change-to-PROVIA flow + recall + shot + `--halt` crashes the native emulator (0xC0000005). It is deterministic and happens only with the mod loaded. The fault is inside the protected FujiMod native code; the root cause is unknown.
6. **Section table (Gate 2):** no constant-address store and no locally derived table-pointer store lands in [0x8A0000, 0x8A0400).
   - The controls pass: positive, negative, and one that exposed and fixed a provenance bug.
   - A relaxed method found the one real table-derived boot store (`0x1fa0` → 0x8A0188, a structure no loader reads).
   - **490,397 stores remain unbounded. Assumption A is strengthened, not proven.**
7. **Flash sites (Gate 3):** PROVEN_BOUNDED 0, CONDITIONAL_BOUND 7 (F03, F05 and the five unreferenced F02/F06/F21/F22/F24), OBSERVED_OUTSIDE 1 (F08), UNKNOWN 2 (F11, F14). **All 10 remain unproven.**
8. **Movie (Gate 4):** NOT-EXERCISED. The two refusals are independent:
   - a warp register-content rule: 0x30 = (4,4) and 0x48 = (992,992), set only on the table-present branch of builder `0x97ea1c` and at `0x97ed50`;
   - a scaler pixel-content rule: a mode 1 START on an all-zero-chroma source, before any warp write.
   No model rule was relaxed.
9. **Feature regression (Gate 5):** the card-film recipe recalls completely (live film 26), and a restart keeps it.
   - The JPEG differs from M36 in exactly 3 bytes, the EXIF timestamps (drive timing); pixels and MakerNote are identical.
   - EXIF tagging is metadata-only and idempotent; 54 characters fit and 55 are refused.
   - The refusal tests pass.
10. **Wi-Fi (Gate 6):** NOT-EXERCISED. No experiment and no upgrade. The pin stays `8ecd0309`.
11. **Tracker:** 4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED, 0 status changes.
12. **Remaining UNKNOWNs:**
    - 10 unproven flash sites (2 strictly UNKNOWN);
    - 15 register writes;
    - DMA maps reaching the candidate;
    - values: 1 bounded / 44 UNKNOWN / 1 UNSAFE_ESCAPE;
    - 1,028 held ABI sites and 301 AAPCS-conditional sites;
    - section-table assumption A.
13. **Integrity:** `records/m37-end` (see its README). The firmware, Jake's checkout (HEAD `<private rev>`, 20 modified tracked entries, 0 untracked) and both FujiMod trees verify unchanged.

## Files modified in M37

| File | Purpose |
|---|---|
| `src/x100t_dev/still_effects.py` | one read-only drive token, `SLOTS`, and `PROFILE_BASE` (pre-change copy `reports/m37-prov/still_effects.py.m36`) |
| `tests/test_m37_gates.py`, `tests/test_m37_scenarios.py`, `tests/conftest.py` | M37 tests and registration |
| `reports/m37_tools/*.py` | section-table scan, flash trace and ledger, Fn1 movie session, Gate 1 runs, tracker, end record |
| `X100T_M37_*.md`, standing docs | reports |

**No mod source changed.**

## Corrections

| # | Earlier claim | Correction |
|---|---|---|
| 59 | M34–M35: F05's destination is the run-time object field `[r4+4]` | It is static `section_table` data (word 0x8A01A8 = 0x1980000), read through header word 1 (`0x9209dc`) |
| 60 | M37 brief: `m35-end` "493 verify" | True at the start of M36. M36's disclosed writes changed 11 more hashed files, so 482 verify; every difference equals `m36-end` |
| 61 | M34/M36: the exchange JPEG is "byte-identical" across runs | It holds only for the same drive timing. The EXIF DateTime fields record emulated time, so a longer drive changes 3 bytes. The invariant is identical decoded pixels and MakerNote |
| 62 | M36 implied the custom-picker display was complete | The slot list's icons are looked up in the pruned row table, so a hidden stored film shows the PROVIA icon (new defect, not fixed) |

## M38 plan (ranked)

1. **Your decision on the slot-list icon defect:** (a) always keep the stored C1–C7 films in the rows, or (b) keep them only while a custom-setting list is open, which needs menu-open detection. Then implement it and rerun the Gate 1 runs.
2. **The `--halt` crash:** narrow it with emulator-only bisection: which of change, recall and shot is needed, and the last mod-visible state before the fault. Report it to Jake if it is a FujiMod defect. No change to protected code.
3. **F11 and F14:** trace their callers' run-time arguments (`0x94dfc8`'s r0; `0x99c96c`'s stack slot), statically and in stock sessions that reach them.
4. **Section table:** reduce the 490,397 unbounded stores whose base is a function argument, by caller-side propagation, keeping the M37 controls.
5. **Movie:** trace which of the six warp-entry callers passes a non-null table in movie mode. No model change.
6. **Wi-Fi:** unchanged. It needs your written authorization of an isolated newer-FujiMod setup (`X100T_M36_WIFI_DECISION.md`).

## Constraints (unchanged)

- No camera, USB, FF80 command, service or updater path, SD boot media, DAT image or physical firmware output.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
