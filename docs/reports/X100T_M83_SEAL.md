# X100T M83 — Seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-18.

## Method

**When.** `records/m83-end` is written after these steps:

- the final regression (X100T_M83_REGRESSION.md);
- the loader and supervisor tests;
- the archive comparison (X100T_M83_ARCHIVE_PROTECTION.md);
- every M83 report, this one included.

A report cannot quote the hash of a seal that contains it. The entry count and the manifest hash are therefore
recorded only in the hand-over note outside the seal.

**Writer.** `reports/m83_tools/write_end_record.py`, through `src/x100t_dev/seal_snapshot.py` (the M69 snapshot form,
with M77's output isolation). It runs under the M83 write guard, which allows `records/m83-end*` and refuses every
earlier milestone's evidence. Its logs go outside the workspace, to `m59-experimental/m83/`.

**Contents:** M82's scope, plus the following:

- **`reports/m83-prov`, recursively:**
  - baseline and archive snapshots;
  - the build matrix and compiler review;
  - Thumb-2: interworking audits, pair comparison and classification, kernel peeks, Thumb-execution analysis and the
    Thumb suite log;
  - playback, RESIZE and stock S RAW measurements, the M81 RESIZE set rerun, PROTECT, mixed-card and malformed-file
    records, and plans;
  - partial-recipe evidence and portrait measurements;
  - stack watches, static checks and NR;
  - run summaries (`runs/custom`, `runs/qual80`);
  - inventory and ledger;
  - the final regression and loader log.
- `reports/m83_tools`, with `blockers.json` and `inventory_updates.json`.
- `mod/x100t_fx_recipes.c` (B-26), `src/x100t_dev/still_effects.py` (a private upstream change kernel words),
  `src/x100t_dev/write_guard.py` and `shims/sitecustomize.py`.
- `tests/test_m83_*.py` and every corrected test (`test_m38_gates`, `test_m77_naming_and_builds`,
  `test_m79_vignette_native`).

**Companions:**

- firmware;
- the approved emulator;
- experimental builds 3–10 (all unchanged in M83) with their patches;
- Jake's checkout state and `git status`.

**Not sealed:**

- The run directories `reports/custom-run/m83-*` and `m60/qual80/m83-*`, with their images, cards and NAND images.
  Their summaries are sealed in `reports/m83-prov/runs`.
- Unsuccessful attempts. They are kept outside the workspace in `m59-experimental/m83/attempts/`, each with a README.

**First writer run.** It archived 3,781 files and wrote its manifest (SHA-256 848248e3…). The final rename,
`records/m83-end.partial` to `records/m83-end`, then failed with WinError 5 (access denied). M78's first writer run
failed the same way. After 20 s the directory could be renamed, which points to a short-lived handle held by another
process. It is kept unchanged as **`records/m83-end-failed-1`** (objects and manifest; no companions). It is not a
seal and is superseded by `records/m83-end`, written by a second run of the same writer.

Between the two runs only this report and the hand-over report changed, by this paragraph and its reference. Every
other manifest line is the same.

## Verification

After writing:

- `records/m83-end` is verified with `seal_snapshot.verify`;
- m69-end through m82-end are verified again;
- the results are in the hand-over note outside the seal.

The 563 unrecovered historical entries remain unverified. No historical manifest was regenerated. No previous seal
was altered: the write guard refused any such write, and the archive comparison checked it.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
