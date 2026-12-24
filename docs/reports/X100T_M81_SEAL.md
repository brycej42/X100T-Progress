# X100T M81 — seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16.

## Method

**When.** `records/m81-end` is written after the final regression (X100T_M81_REGRESSION.md) and after every M81 report, this one included. A report cannot quote the hash of a seal that contains it. The entry count and manifest hash are therefore recorded only in the seal itself (`records/m81-end/sources.sha256`), checked by `seal_snapshot.verify`, and given in the hand-over note.

**Writer.** `reports/m81_tools/write_end_record.py`, through `src/x100t_dev/seal_snapshot.py` (the M69 snapshot form, with M77's output isolation). Its logs go to `m59-experimental/m81/`, outside the workspace.

**Contents:** M80's scope, plus:

* `reports/m81-prov`, recursively: plans, RESIZE, CROP, RAF, SMOOTH SKIN, memory, the run summaries, build 10's patch and identity, inventory, ledger, final regression;
* `reports/m81_tools`;
* `adapted/upstream-m81/smooth-skin`;
* `mod/x100t_playback.c`, `mod/x100t_raf_geometry.c`, `mod/x100t_shape.c/.h`, `mod/x100t_still_effects.c`, `mod/x100t_fx_memory.c`;
* `src/x100t_dev/still_effects.py`;
* the loader and runner;
* `tests/test_m81_*.py`, `tests/host/raf_host.c` and the corrected tests.

**Companions:**

* firmware;
* approved emulator;
* experimental builds 3–9 (unchanged in M81) and build 10 (new), with `m81-b22.patch` and `m81-pc-test.patch`;
* Jake's checkout state;
* `git status`.

**Not sealed:** the run directories in `reports/custom-run/m81-*` and `m60/qual80/m81-*` with their images. Their reports are sealed as `reports/m81-prov/runs`.

**If the final rename fails on Windows:** M78's rule applies.

## Verification

After writing:

* m69-end through m81-end are verified with `seal_snapshot.verify`;
* the results are in the hand-over note outside the seal.

The 563 unrecovered historical entries remain unverified. No historical manifest was regenerated, and no previous seal was altered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
