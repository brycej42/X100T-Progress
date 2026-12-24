# X100T M81 — regression (§15)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16.

* **Command:** `sh reports/m81_tools/regress.sh reports/m81-prov/final`.
* **Environment:** the approved environment (`env.sh` + `fork_env.sh`), run alone, faulthandler on.
* **Isolation:** no emulator job ran, and no workspace file was edited, during the run.
* **Console log:** outside the workspace, `m59-experimental/m81/final-regress-1.log`.

## 1. Result

| Measure | Value |
|---|---|
| Result | **3,610 passed / 0 failed / 0 skipped**, exit 0, 977.04 s |
| Against M80 | 3,575 → 3,610: **+35**; 0 removed |
| New tests | `tests/test_m81_playback.py` 12, `tests/test_m81_raf_geometry.py` 20, `tests/test_m81_dev_switches.py` 3 |
| Handled Unicorn faults | **78** (M80: 79); 0 fatal. The one difference is `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` (10 against 11) |
| Freeze | 192,293 files before, 192,301 after |
| Differences by category | 23 GENERATED TEST OUTPUT (host executables, `raf_host.exe` included), 5 TEMPORARY WORKING FILE (film-ui thunks), 3 RUN OUTPUT |
| Mutations / unexpected | **0 mutations, 0 unexpected** (116,968 immutable inputs); every host-harness source unchanged |

**The fault difference.**

* That test boots stock firmware with no mod; nothing M81 changed lies on its path.
* Its count has alternated between 10 and 11 across final regressions before: M73 10, M74 11, M75–M76 10, M77–M80 11.
* Run alone twice after the regression (`m59-experimental/m81/fault-rerun-{1,2}.log`), it gave 10 both times and passed.
* It is recorded as known run-to-run variation, not as an M81 effect.

**Other checks** (`post-regression.txt`):

* Taylor's engines and halation: 27 files, 0 changed against records/m80-end.
* The VIGNETTE tone-effects copy: 7 files, 0 changed.
* The SMOOTH SKIN copy: four SHA-256 pins, checked by `tests/test_m81_dev_switches.py`.
* Jake's checkout: HEAD `<private rev>`, status identical to records/m80-end.

## 2. Corrections and the pre-regressions

**First frozen run, stopped.**

* It was started after the standing records were regenerated, but before the two blocker-database pins were corrected.
* It was stopped during its first freeze (no pytest had started), and its empty output directory was removed.

**Pre-regression.**

* `m59-experimental/m81/pre-regress-2.log`, `-m "not boots"`: 1 failed, 3,553 passed, 56 deselected (3,610 in all).
* The failure was `tests/test_m78_vignette.py::test_mod_integration_is_a_native_effect_value`. Its source-order check expected `vignette(…)` to be followed directly by `grain(`.

**M81 corrections.** Each is marked in the test with its reason, and none removes or weakens a check:

* `tests/test_m78_vignette.py`:
  * It asserts that M81's two define-gated calls (`PIPELINE(n);` and `smooth_skin(…)`) compile to nothing by default.
  * It asserts their placement after VIGNETTE and before grain.
  * It then removes only those lines and applies M78's check unchanged.
* `tests/test_m78_standing.py`: B-01..B-23 in order, then B-24, B-25.
* `tests/test_m77_naming_and_builds.py`: milestone M81, 25 blockers, B-18..B-20 at 18–20, the B-01..B-23 prefix.
* `tests/test_m80_playback.py`: (2496, 928) → (2496, 920). An S capture writes 920; 928 is listed nowhere.
* `experimental/m63_loader/test_loader.py`: the unknown build is '11'.

M80's two correction annotations are kept, and so is `test_m57_settings.py::test_value_out_of_range_refuses_the_record[22]`.

## 3. Outside `tests/`

* `experimental/m63_loader/test_loader.py`: 10 passed.
* `experimental/m80_supervisor/test_supervise.py`: unchanged in M81.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
