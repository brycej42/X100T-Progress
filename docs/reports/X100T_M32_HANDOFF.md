# X100T milestone 32: handoff and M33 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties and andywot. Language-font bank by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused in M32; FujiMod's catalog and emulator were read and run unmodified (fork pin `8ecd0309`).*

2026-11-19.

## Read in this order

1. `X100T_M32_STOP_REPORT.md`: why M32 stopped at Gate 2 and resumed on your instruction
2. `X100T_M32_BASELINE_AND_INTEGRITY.md`
3. `X100T_M32_MEMORY_SAFETY_AUDIT.md`
4. `X100T_M32_FEATURES_AND_TESTS.md`
5. `X100T_M32_CORRECTION.md` (entries 26–36)
6. TEST_RESULTS.md (M32 section)

## What M32 established

- **Baseline** reproduced on a frozen workspace: 1,824 passed, 0 differences in 1,698 input files.
- **Whole-candidate watch**, stock only: **0 candidate writes** through boot, menu, photo, extended playback, bracketing, a second photo, language change and restore (dynamic, via the checked menu route), the wireless page and eject.
  - Movie and the WLAN key are NOT-EXERCISED (refusals recorded).
  - Positive controls caught DMA (patched language rows) and CPU stores (mod run).
- **Strict ledger:** F03 is now UNKNOWN (12 UNKNOWN in all) and F10 is bounded. The M31 test was weaker than a proof.
- **Edges:** F16 loads [0x130000, 0x4D0000) and F19 loads from 0x640000. Both run-time, zero margin.
- **DMA:** the catalog's DMA maps reach the whole candidate. The 15 register writes stay UNKNOWN.
- **Values:** reproduced exactly (1 / 44 / 1). ABI: 1,028 held.
- **Features:**
  - recipe EXIF verified metadata-only;
  - a hidden film's output is unchanged;
  - **hide-films picker defect found, not fixed**.
  - Tracker: 0 status changes.
- **Regression:** **1,867 passed** (see TEST_RESULTS.md); `records/m32-end`.

## M33 priorities (ranked by safety impact)

1. **The descriptor directory at `0x8A0000`.** Find what fills it and from where (likely a NAND header). If it is static data, F16 and F19 can be bounded; F16 ends exactly at 0x4D0000.
2. **F03 and the other 11 UNKNOWN sites:**
   - targets for the indirect calls inside `0x951ffc` and `0x42190`;
   - function-pointer tables for the 5 functions with no direct caller.
3. **Hide-films picker defect.** Republish rows after a recall into a hidden film. This needs your decision, because it changes emulator-mod film behavior. Then a run must show the current film's row.
4. **Movie** (static characterization of the warp refusal) and **WLAN** (a checked body input). Both stay NOT-EXERCISED until modeled honestly.
5. **The 15 register writes and the DMA maps.** They need device evidence (OFFLINE-REQUIRED for proof).
6. **An independent per-value method** for the 44 UNKNOWN values (a second implementation, not a rerun).

## Constraints (unchanged)

- No camera, USB, FF80 command, service mode, ROM or flash capture, SD boot media, DAT image or RAM payload.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
