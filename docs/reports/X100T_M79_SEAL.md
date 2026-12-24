# X100T M79 — seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15.

## Method

* **When:** `records/m79-end` is written after the final regression (X100T_M79_REGRESSION.md) and after every M79 report, this one included. A report cannot quote the hash of a seal that contains it, so the seal's entry count and manifest hash are recorded only in the seal itself (`records/m79-end/sources.sha256`) and checked by `seal_snapshot.verify`.
* **Writer:** `reports/m79_tools/write_end_record.py`, through `src/x100t_dev/seal_snapshot.py` (M69 snapshot form; M77 output isolation).
* **Output isolation:** the writer refuses as inputs:
  * anything inside the seal or its staging directory;
  * its own stdout/stderr;
  * the outputs named on its command line.

  Its logs are written to `m59-experimental/m79/`, outside the workspace. Every input is re-checked after archiving.
* **Contents** (inputs as listed in the writer):
  * every top-level `*.md` and `X100T_*.json`;
  * `reports/m79-prov` (recursively) and `reports/m*_tools/*.py`;
  * the M79-changed mod, src and runner files and the loader;
  * `tests/test_m[4-7][0-9]_*.py` (the M79 tests and corrections included) and the host harnesses;
  * the copied engines (`adapted/taylor`, `adapted/x100t/halation`, `adapted/upstream-m78`);
  * the `m79-*` runs in `reports/custom-run`.
* **Companions:** firmware, approved emulator, experimental builds 3–9 (`experimental.sha256`, build 9 from `reports/m79-prov/experimental/pkg9.sha256`), Jake's checkout state, and `git status`.
* **What is not sealed:** the VIGNETTE planes (124 MB). They were moved to `m59-experimental/m79/vignette-planes/`; their SHA-256 values and sizes are sealed in `reports/m79-prov/vignette/planes.sha256`.
* **Windows rename failure:** if the final rename of the staging directory fails, M78's rule applies. The partial record is kept as `records/m79-end-failed-N`, nothing is deleted, and the writer is rerun into a fresh `records/m79-end`.

## Verification

After writing, m69-end through m79-end are verified with `seal_snapshot.verify` (every entry present and equal), and M79 drift is checked as 0. The results are in the hand-over note outside the seal (`side-session-notes/…/m79-handover.md`) and in the final report to the session.

The 563 unrecovered historical entries remain unverified. No historical manifest was regenerated.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
