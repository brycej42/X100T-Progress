# X100T M84 — Seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19.

## 1. When

`records/m84-end` is written after these steps:

* the final regression (FINAL_REGRESSION);
* the loader and supervisor tests;
* the end-of-M84 seal and archive checks (section 3);
* every M84 report, this one included, and the standing documents.

A report cannot quote the hash of a seal that contains it, so the entry count and the manifest SHA-256 are published
only in the hand-over note outside the seal (`m84-handover.md` in the shared notes folder).

## 2. Writer and contents

**Writer:** `reports/m84_tools/write_end_record.py`, copied from M83's, through `src/x100t_dev/seal_snapshot.py` (M69
snapshot form, M77 output isolation). It runs under the M84 write guard, which allows `records/m84-end*` and refuses
every earlier milestone's evidence. Its logs are written outside the workspace (`m59-experimental/m84/`). It refuses
to overwrite.

**Contents:** M83's scope, plus:

* `reports/m84-prov`, recursively:
  * baseline and archive snapshots, and the end-of-M84 seal checks;
  * upstream records and the supplement;
  * build matrix, -Oz and default configurations;
  * playback CROP and mixed cards;
  * interworking audits and the Thumb regression log;
  * framing peeks, stack high-water marks and plans;
  * run summaries (`runs/custom`, `runs/qual80`);
  * the final regression and the loader log.
* `reports/m84_tools`.
* `src/x100t_dev/still_effects.py`, `mod/x100t_framing.c`, `tests/host/framing_host.c`, `tests/test_m80_playback.py`
  and `tests/test_m84_framing.py`.

**Companions:**

* the firmware;
* the approved emulator;
* experimental builds 3–10, all unchanged in M84;
* Jake's checkout state and `git status`.

**Not sealed:**

* The run directories (`reports/custom-run/m84-*`, `m60/qual80/m84-*`). Their summaries are sealed.
* Unsuccessful attempts. They are kept in `m59-experimental/m84/attempts/` with notes. Among them is final regression
  attempt 1.

## 3. Verification

**Before writing** (`reports/m84-prov/baseline/seals-after.json`, `archive/`):

* m69-end through m83-end are verified again: entries, bad and missing.
* The protected archive (write_guard.protected_files) is snapshotted again and compared with M84's start snapshot,
  contents and modification times.
* The files protected in M83 are compared with M83's end-of-work snapshot.

**After writing:** `records/m84-end` is verified with `seal_snapshot.verify`. The results are in the hand-over note.

No historical manifest was regenerated and no previous seal was altered. The 563 unrecovered historical entries
(B-09) remain unverified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
