# X100T M87 — Seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-24.

## 1. Order

`records/m87-end` is written last, after:

1. the final regression, run alone (X100T_M87_FINAL_REGRESSION.md);
2. the loader and supervisor tests;
3. a second check of the seals m69 to m86;
4. every M87 report, this one included, and the standing documents;
5. the answer-class check over every published M87 report. One bad class stops the seal before anything is written.

A report cannot quote the hash of a seal that contains it. The entry count and the manifest SHA-256 are therefore published only in the hand-over
note outside the seal (`m87-handover.md` in the shared notes folder).

## 2. Contents

M86's scope, plus:

* `reports/m87-prov`: baseline, upstream records, plans, phone, bracket, flow, framing, conversion, film, compiler, stack, long-session and grain results, and
  the final regression;
* `reports/m87_tools`, the M87 tests and the tests M87 changed;
* the changed mod sources, the experimental runner and the virtual phone client;
* the hashes of the approved emulator and of the experimental builds.

**Not sealed:** the run folders (`reports/custom-run/m87-*`, `m60/qual80/m87-*`), whose summaries are sealed, and the unsuccessful attempts, which are kept on disk.

## 3. Verification

The writer refuses to overwrite and runs under write guard 87, which refuses every earlier milestone's evidence. After writing, the seal is read back by
a separate check: every entry is hashed again from the stored copy and compared with the manifest. The result is in the hand-over note.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
