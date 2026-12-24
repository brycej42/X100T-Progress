# X100T M82 — seal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16.

## Method

**When.** `records/m82-end` is written after the final regression (X100T_M82_REGRESSION.md) and after every M82 report,
this one included. A report cannot quote the hash of a seal that contains it, so the entry count and manifest hash are
recorded only in the hand-over note outside the seal.

**Writer.** `reports/m82_tools/write_end_record.py`, through `src/x100t_dev/seal_snapshot.py` (the M69 snapshot form,
with M77's output isolation). Its logs go to `m59-experimental/m82/`, outside the workspace.

**Contents:** M81's scope, plus:

* `reports/m82-prov`, recursively: stock RAW, plan-m82, playback, Thumb audits, comparison and classification, SMOOTH
  SKIN, setter audit, stack, Chrome and VIGNETTE measurements, the run summaries (`runs/custom`, `runs/qual80`),
  inventory, ledger, final regression and loader log;
* `reports/m82_tools`;
* the mod sources (the four Thumb-capable files, `x100t_fx_settings.h`, `x100t_still_effects.c`,
  `x100t_still_entry.S`), `src/x100t_dev/still_effects.py`, `fx_menu.py`, `custom_run.py`;
* `tests/test_m82_*.py` and every corrected test.

**Companions:**

* firmware;
* approved emulator;
* experimental builds 3–10 (all unchanged in M82) with their patches;
* Jake's checkout state;
* `git status`.

**Not sealed:** the run directories in `reports/custom-run/m82-*` and `m60/qual80/m82-*` with their images, cards and
NAND images. Their summaries are sealed as `reports/m82-prov/runs`. Unsuccessful attempts are kept outside the
workspace in `m59-experimental/m82/`.

## Verification

After writing:

* m69-end through m82-end are verified with `seal_snapshot.verify`;
* the results are in the hand-over note outside the seal.

The 563 unrecovered historical entries remain unverified. No historical manifest was regenerated, and no previous
seal was altered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
