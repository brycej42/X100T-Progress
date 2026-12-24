# X100T M79 — regression (§15)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Command: `bash reports/m79_tools/regress.sh reports/m79-prov/final`, run alone in the approved environment (`env.sh` + `fork_env.sh`), with faulthandler on (`python -X faulthandler`). No other emulator process ran during it. Its console log is outside the workspace: `m59-experimental/m79/final-regress-2.log`.

## 1. Result

| Measure | Value |
|---|---|
| Result | **3,552 passed / 0 failed / 0 skipped**, exit 0, 14 min 23 s |
| Against M78 | M78 had 3,536. The difference is +16: the 15 cases of `tests/test_m79_vignette_native.py` plus one parametrized case, not attributed (no test function was added or removed elsewhere; `test_m78_vignette.py` replaced one test with one) |
| Handled Unicorn faults | 79, identical by test and by innermost frame to M78's final (`faults.txt`); 0 fatal; 1 thread |
| Freeze | 180,493 files before, 180,496 after. Scope: top-level files, `adapted/`, `experimental/`, `mod/`, `records/`, `reports/`, `src/`, `tests/` |
| Differences by category | 21 GENERATED TEST OUTPUT (host executables, rebuilt by their tests), 5 TEMPORARY WORKING FILE (film-ui thunks, per process), 1 GENERATED TEST FIXTURE (`reports/parser-host/case.jsn`), 3 RUN OUTPUT (this run's own files) |
| Mutations / unexpected | **0 mutations, 0 unexpected** (110,023 immutable inputs); every host-harness source unchanged |

**Other checks** (`post-regression.txt`):

* Taylor's engines and halation: 27 files, 0 changed.
* tone-effects copy (with VIGNETTE): 7 files, 0 changed.
* Jake's checkout: HEAD `<private rev>`, status identical to `records/m78-end`. Its `origin/main` ref reads `<private rev>`; nothing was fetched into that checkout.

## 2. The stopped first run

The first final run (`final-regress-1.log`) was stopped after a few minutes, before pytest finished. Static reading showed it would fail two pins that M79's own changes had made stale:

* the standing blocker database moved to M79;
* '9' became a valid build.

Its partial output was moved, not deleted, to `m59-experimental/m79/final-stopped-1`. The three affected tests were corrected, each marked "M79 correction" (`tests/test_m77_naming_and_builds.py`, `tests/test_m78_standing.py`, `experimental/m63_loader/test_loader.py`). They passed in a focused run (57 passed), and the regression was then rerun in full into `reports/m79-prov/final`.

**Earlier pre-regression** (`m59-experimental/m79/pre-regress-1.log`): 16 failed and 3,521 passed. All 16 failures were VIGNETTE layout pins, corrected as listed in X100T_M79_NATIVE_VIGNETTE.md §4.

## 3. Outside `tests/`

`experimental/m63_loader/test_loader.py` is not part of `pytest tests`. It was run in the focused set: 10 tests, passed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
