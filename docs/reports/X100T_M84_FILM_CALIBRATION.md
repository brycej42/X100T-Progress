# X100T M84 — Film calibration

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **All 20 film calibrations are preserved, unchanged. VERIFIED (source identity and output identity).**

## 1. Preservation

* Of the 3,781 files sealed in records/m83-end, only two source files changed in M84: `src/x100t_dev/still_effects.py`
  (build switches) and `tests/test_m80_playback.py` (the annotated default correction). The film sources are
  byte-identical to the seal, including `src/x100t_dev/film_transfer.py`, the M52 relative-to-PROVIA transfer that
  generates the added rows.
* Switching to the Thumb default changes only the four management files; the film tables are built from the same
  sources. The every-effect capture is byte-identical in ARM and Thumb (SHA-256 274777d0…).
* The final regression's film and pixel suites pass on the default (FINAL_REGRESSION).

## 2. Per-output review (a private upstream change)

a private upstream change (merged 2026-12-16) applies one measured chroma correction (Cr 0.88, Cb 0.84) to every X-Trans II and EXR II
body, measured on another body's emulator live recipe. **REFERENCE ONLY, not applied**, as in M83:

* The X100T's added rows are already relative to the X100T's own PROVIA, so a body-level scale would apply the sensor
  difference twice.
* There is no X100T camera reference for either number.
* Existing calibration tables are never replaced automatically.

Per output:

| Output | Applicable? |
|---|---|
| Stock films | stock tables; nothing to apply |
| Added films and card films | would double-correct |
| Live-view preview | the mod does not color the preview; not applicable |
| RAW CONVERSION | uses the same rows as capture, so the same answer |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
