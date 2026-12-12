# X100T milestone 74 handoff

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Emulator only. Nothing committed or pushed. No camera was touched, no upstream was contacted, and no physical installation package was made. Record: `records/m74-end` (snapshot seal).

## Summary

* **No mod change.** The build is still M73's plan-f (`reports/m73-prov/plan-f`, image 308,284 bytes, `d47511d1…58bb`, headroom 19,396 to `--card-budget 327680`).
* **Experimental runner corrections.** Both are in `experimental/m63_loader/run.py`; the pre-change copy is `reports/m74-prov/pre-change/run.py.m73`, and the 9 loader tests pass.
  * After `PO`, the runner re-applies the sensor scene and re-asserts every `S:` control position.
  * `--face-results empty` is new and opt-in.
* **Photographed in the emulator:**
  * the M73 RAW difference explained;
  * half steps across stock power-off and a cold power-on;
  * C2 save and recall;
  * genuine CL and CH bursts;
  * FILM SIMULATION BKT with all 20 picker films;
  * the burst-effect matrix.
* **Not built:**
  * grain bracketing: its semantics are not established;
  * fractional RAW CONVERSION: the conversion rows are not traced, B-12.
* **Inventory:** 16 / 7 / 3 / 15 / 24 (verified / partial / host only / blocked / not implemented). FILM SIMULATION BKT and the continuous-burst pass limitation moved from EMULATOR PARTIAL to EMULATOR VERIFIED.

## Reports

| Report | Track | Status |
|---|---|---|
| X100T_M74_RAW_INTEGRITY.md | A | Cause established: AF-S focus timing; in manual focus plan-c, plan-d and stock RAFs are byte-identical |
| X100T_M74_TONE_PERSISTENCE.md | A | Verified across stock power-off and cold power-on; C2 verified; anchor rule kept |
| X100T_M74_MULTIFRAME_CAPTURE.md | B | Single, CL, CH verified as native presses; CH rate not reproduced |
| X100T_M74_FILM_BRACKETING.md | B | All 20 picker films verified with declared face results |
| X100T_M74_BURST_EFFECTS.md | C | Tone in CL, CH, BKT; mod effects skipped in CONTINUOUS, applied in BKT |
| X100T_M74_GRAIN_BRACKETING.md | D | Not implemented: semantics not established |
| X100T_M74_TONE_RAW_CONVERSION.md | E | Not implemented: rows and commit offsets not traced |
| X100T_M74_EMULATOR_CAPABILITIES.md | F | Audit; no emulator change |
| X100T_M74_EXR2_RECONCILIATION.md | F | Index 25 → 29 assets; X-E2S face latency declared |
| X100T_M74_MEMORY_ACCOUNTING.md | G | Unchanged, 308,284 B; nothing reclaimed |

## Corrected harness defects

1. **Flat field after `PO`.** `board.power_on` reopens with fresh RAM and keeps only NAND and the card, so the sensor scene was lost. The runner now re-applies it. The pilot is kept as `-flat`.
2. **Controls reset after `PO`.** Dial and switch positions returned to defaults, which made images brighter. The runner now re-asserts them. The pilot is kept as `-undialed`.
3. **FILM SIMULATION BKT saved no frame.** Without face results the bracket never completes, so `--face-results empty` was added (opt-in).
4. **Custom-slot save.** On the slot page, BACK raises the save dialog. The three attempts that omitted it are kept as failed: `m74-c-c2`, `m74-c2-c2`, `m74-c3-c2`.
5. **ACROS reference.** The mono row path set SHARPNESS. It was rerun as `m74-b-g-acros-hl+1.5b`.

## Corrected photographic attribution

M72/M73 attributed the plan-c and plan-d CFA difference (5.27 %) to the builds. It was the focus position latched while the AF-S lens was still moving (X100T_M74_RAW_INTEGRITY.md). No RAF was modified, and no RAW preservation assertion was weakened.

## Results to keep

* **Persistence.** Photographs after a stock power-off and cold power-on equal their uncycled twins (max difference 0):
  * HL +1 (stock);
  * HL +1.5;
  * SH −0.5.
  A native step after the restore gives exactly +2. An unsaved CUSTOM 7 recalls 0.
* **C2 sequence** (`m74-c4-c2`): +1.5, then 0, then +1.5 after SELECT CUSTOM SETTING, then +1.5 after a cycle. Each is max 0 to its reference.
* **FILM SIMULATION BKT.** 9 bracket runs, 27 frames. Every frame equals the single shot of its film (max 0) and carries its own FilmMode and sequence 1/2/3. Frames are pairwise distinct. Brackets work with HL +1.5, with Color Chrome, and after a power cycle.
* **Bursts.** CL and CH give 16–17 frames from one 200 M-instruction press, each equal to the single shot. The rate is about 3 frames/s by EXIF in both modes.
* **Burst effects.**

  | Capture | Color Chrome (and other mod effects) | Tone |
  |---|---|---|
  | CL / CH | absent: the CL chrome frames equal the neutral single shot | present |
  | FILM SIMULATION BKT | present, 3 of 3 | present |

## Final regression

* **Final:** `reports/m74-prov/final/`, run alone with M73's invocation (`python -m pytest tests -q -p no:cacheprovider`). No file was edited while it ran.
  * 3,466 passed, 0 failed, 0 skipped in 841.99 s. The 3,458 M73 tests are kept, and 8 are new.
  * Freeze: 66,543 inputs before and after, 0 input mutations.
  * Integrity: firmware, emulator, trees and Jake's checkout are OK. Jake's status is identical to `records/m73-end`, and the adapted engines are 27 of 27 unchanged.
  * Handled faults: 79 (M73: 78), in 1 distinct thread. Per test they are identical to M73 except `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`, which has 11 reports instead of 10 (innermost `exr2.py:853 run`). It is the same test that differed between M72 (11) and M73 (10); the cause was not investigated, and the test passes.
  * Correction activation lines: 0. Unexpected or fatal faults: 0.
* **First final run, kept:** `reports/m74-prov/final-nofh/`.
  * Run with `-p no:faulthandler`: 3,466 passed in 854.51 s, 0 input mutations of 66,528.
  * It records no handled faults because faulthandler was off, so it was rerun with M73's invocation above to make the fault counts comparable.

## Blockers added

* **B-13:** X100T face-detector latency is unmeasured.
* **B-14:** burst memory ownership for still passes is not established.

B-12 is unchanged.

## Next

See `X100T_NEXT_MILESTONE.md` (75). M75 was not begun.

Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
