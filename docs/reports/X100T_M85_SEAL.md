# X100T M85 — Seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-20.

## 1. When

`records/m85-end` is written after these steps:

* the final regression (FINAL_REGRESSION);
* the loader and supervisor tests;
* the end-of-M85 seal and archive checks (section 3);
* every M85 report, this one included, and the standing documents.

A report cannot quote the hash of a seal that contains it, so the entry count and the manifest SHA-256 are published
only in the hand-over note outside the seal (`m85-handover.md` in the shared notes folder).

## 2. Writer and contents

**Writer:** `reports/m85_tools/write_end_record.py`, copied from M84's, through `src/x100t_dev/seal_snapshot.py`. It
runs under the M85 write guard, which allows `records/m85-end*` and refuses every earlier milestone's evidence. It
refuses to overwrite.

**Contents:** M84's scope, plus:

* `reports/m85-prov`, recursively:
  * baseline, seal inventory and archive snapshots;
  * upstream records;
  * build 11 identity, source revision, B-22 patch and build scripts;
  * framing measurements and the framing plan;
  * stack high-water marks and stress counters;
  * B-27 records and recipe results;
  * the build comparison;
  * run summaries (`runs/jobs`, `runs/reports`);
  * the final regression, the loader log and the standing rerun.
* `reports/m85_tools`.
* `mod/x100t_framing.c`, `src/x100t_dev/still_effects.py`, `tests/host/framing_host.c`.
* The M85 tests and the tests corrected in M85.
* The experimental loader and runner.

**Companions:**

* the firmware;
* the approved emulator;
* experimental builds 3–10, unchanged in M85;
* build 11's package hash (`pkg11.sha256`);
* Jake's checkout state and `git status`.

**Not sealed:**

* The run directories (`reports/custom-run/m85-*`, `m60/qual80/m85-*`). Their summaries are sealed.
* Build 11's 15 MB package. Its hash is sealed, and the package stays in `m59-experimental/m85/pkg11`.
* Unsuccessful attempts. They are kept in `m59-experimental/m85/attempts/` with notes.

## 3. Verification

**Before writing** (`reports/m85-prov/baseline/seals-after.json`, `archive/`):

* m69-end through m84-end are verified again.
* The protected archive is snapshotted again and compared with M85's start snapshot.
* Files protected in M84 are compared with M84's end-of-work snapshot.

**After writing:** `records/m85-end` is verified with `seal_snapshot.verify`. The results are in the hand-over note.

**First record withdrawn:** a first `records/m85-end` (4,115 entries, verified) was withdrawn before hand-over, because six
sealed M85 reports used answer classes outside the approved set. It is preserved unchanged in
`m59-experimental/m85/attempts/m85-end-attempt-1` with a note. The reports were corrected and the record written again.

No historical manifest was regenerated and no previous seal was altered. The 563 unrecovered historical entries
(B-09) remain unverified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
