# X100T M80 — regression (§15)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15.

* **Command:** `bash reports/m80_tools/regress.sh reports/m80-prov/final`.
* **Environment:** the approved environment (`env.sh` + `fork_env.sh`), run alone, with faulthandler on (`python -X faulthandler`).
* **Isolation:** no other emulator process ran, and no file was edited while it ran.
* **Console log:** outside the workspace, at `m59-experimental/m80/final-regress-1.log`.

## 1. Result

| Measure | Value |
|---|---|
| Result | **3,575 passed / 0 failed / 0 skipped**, exit 0, 884.15 s |
| Against M79 | 3,552 → 3,575: **+23**, all `tests/test_m80_playback.py`; 0 removed (X100T_M80_TEST_INVENTORY.md) |
| Handled Unicorn faults | 79, identical to M79's final by test and by innermost frame (`faults.txt`); 0 fatal; 1 thread |
| Freeze | 186,241 files before, 186,249 after |
| Differences by category | 22 GENERATED TEST OUTPUT (host executables, `playback_host.exe` included), 5 TEMPORARY WORKING FILE (film-ui thunks), 3 RUN OUTPUT |
| Mutations / unexpected | **0 mutations, 0 unexpected** (113,470 immutable inputs); every host-harness source unchanged, `mod/x100t_playback.c` and `tests/host/playback_host.c` included |

**Other checks** (`post-regression.txt`):

* Taylor's engines and halation: 27 files, 0 changed.
* The tone-effects copy: 7 files, 0 changed.
* Jake's checkout: HEAD `<private rev>`, status identical to `records/m79-end`.

## 2. Corrections and the pre-regression

**Pre-regression** (`m59-experimental/m80/pre-regress-2.log`, `-m "not boots"`): 2 failed, 3,517 passed, 56 deselected (3,575 in all).

Both failures were blocker-database pins made stale by M80's B-21–B-23. Each was corrected with an "M80 correction" note that keeps the original check on the unchanged prefix:

* `tests/test_m78_standing.py::test_blockers_add_b20_and_remove_none`: B-01..B-20 in order, B-20 still closed, then B-21..B-23.
* `tests/test_m77_naming_and_builds.py::test_inventory_keeps_65_and_ledger_78`: milestone M80, 23 blockers, B-18..B-20 at positions 18–20.

No test was removed or weakened. A focused run passed: 35 tests.

## 3. Outside `tests/`

Run in the focused set (22 passed):

* `experimental/m80_supervisor/test_supervise.py`: 12 cases;
* `experimental/m63_loader/test_loader.py`: 10.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
