# X100T M80 — seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15.

## Method

**When.** `records/m80-end` is written after the final regression (X100T_M80_REGRESSION.md) and after every M80 report, this one included. A report cannot quote the hash of a seal that contains it. The entry count and manifest hash are therefore recorded only in the seal itself (`records/m80-end/sources.sha256`) and checked by `seal_snapshot.verify`.

**Writer.** `reports/m80_tools/write_end_record.py`, through `src/x100t_dev/seal_snapshot.py` (the M69 snapshot form, with M77's output isolation).

**Output isolation.** The writer refuses as inputs:

* the seal and its staging directory;
* its own stdout and stderr;
* the outputs named on its command line.

Its logs go to `m59-experimental/m80/`, outside the workspace.

**Contents:** M79's scope, plus:

* `reports/m80-prov` (recursively);
* `reports/m80_tools`;
* `mod/x100t_playback.c`;
* `src/x100t_dev/still_effects.py`;
* the supervisor and its tests;
* `tests/test_m80_playback.py` and `tests/host/playback_host.c`;
* the two corrected tests;
* the top-level `m80-*` run logs.

The test glob now includes `test_m8*`.

**Companions:**

* firmware;
* approved emulator;
* experimental builds 3–9, all unchanged in M80;
* Jake's checkout state;
* `git status`.

**Not sealed:** the run directories in `reports/custom-run/m80-*`, with their JPEG and RAF files. Their measurements are sealed in `reports/m80-prov`.

**If the final rename fails on Windows,** M78's rule applies: the partial record is kept as `records/m80-end-failed-N`, and the writer is rerun into a fresh `records/m80-end`.

## Verification

After writing:

* m69-end through m80-end are verified with `seal_snapshot.verify`;
* M80 drift is checked as 0.

The results are in the hand-over note outside the seal (`side-session-notes/…/m80-handover.md`).

The 563 unrecovered historical entries remain unverified. No historical manifest was regenerated, and no previous seal was altered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
