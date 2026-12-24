# X100T M82 — regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16.

* **Command:** `sh reports/m82_tools/regress.sh reports/m82-prov/final`.
* **Environment:** the approved environment (`env.sh` + `fork_env.sh`), with every M81/M82 switch unset, run alone,
  faulthandler on.
* **Isolation:** no emulator job ran, and no workspace file was edited, during the run.
* **Console log:** outside the workspace, `m59-experimental/m82/final-regress-1.log`.

## 1. Result

| Measure | Value |
|---|---|
| Result | **3,626 passed / 0 failed / 0 skipped**, exit 0, 894.88 s |
| Against M81 | 3,610 → 3,626: **+16**; 0 removed |
| New tests | `tests/test_m82_interworking.py` 5, `tests/test_m82_smooth_skin.py` 6, `tests/test_m82_evidence.py` 4 |
| Added parametrized case | `test_m57_settings.py::test_value_out_of_range_refuses_the_record[23]` (FX_LIMITS has 24 entries) |
| Handled Unicorn faults | **79** (M81: 78); 0 fatal. The one difference is `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` (11 against 10), the known 10/11 variation (M73 10, M74 11, M75–M76 10, M77–M80 11, M81 10) |
| Freeze | 201,866 files before, 201,869 after |
| Differences by category | 23 GENERATED TEST OUTPUT (host executables), 5 TEMPORARY WORKING FILE (film-ui thunks), 3 RUN OUTPUT |
| Mutations / unexpected | **0 mutations, 0 unexpected** (120,842 immutable inputs); every host-harness source unchanged |

**Other checks** (`post-regression.txt`):

* Taylor's engines and halation: 27 files, 0 changed against the sealed copies.
* The VIGNETTE tone-effects copy: 7 files, 0 changed.
* The SMOOTH SKIN engine copy: four SHA-256 pins, checked by `tests/test_m81_dev_switches.py` (passed).
* Jake's checkout: HEAD `<private rev>`, status identical to records/m81-end.

## 2. Pre-regressions and corrections

**Pre-regressions** (`-m "not boots"`):

* `m82/pre1-interrupted.out`: interrupted by a system fork failure (0xC000026B); kept.
* `m82/pre2.out`: run before the SMOOTH SKIN pins were corrected: 47 failed, 3,522 passed, 56 deselected. Every failure was a pin on the effect count, limits, rows or slots, or on M81's "absent by default" property; the corrections below address them.
* `m82/pre3.out`: after all source and test edits, **3,570 passed, 56 deselected, 0 failed**.

**M82 corrections.** Each corrected test carries an "M82 correction" annotation with its reason. None removes or weakens
a check; each moves a pin to the native SMOOTH SKIN value or to M82's blocker database:

* FX_LIMITS gains a 24th entry, 3 (SMOOTH SKIN): `test_m47_effects`, `test_m48_settings`, `test_m55_leaks`,
  `test_m56_borders`, `test_m58_negative`, `test_m64_mono_color`, `test_m78_vignette`, `test_m79_vignette_native`
  (limit strings, value counts, names).
* `test_m57_settings`:
  * value lists gain one zero;
  * the unknown-value property moves to index 24 (count 25);
  * the slot entries add `FX_SMOOTH_SKIN` at 0x413.
* CREATIVE EFFECTS rows gain 23: `test_m58_negative`, `test_m64_mono_color`. `test_m66_setting_control` checks the
  page, VIGNETTE and SKIN rows at the end.
* Slot entries: `test_m64_recipe_update`, `test_m65_native_menu`.
* `test_m81_dev_switches`: the "SMOOTH SKIN absent by default" property became M82's assertions. The `#ifdef` override
  is development-only, the no-op define is gone, the pass reports status 6 in a conversion, and the lease condition
  excludes conversions. The engine SHA-256 pins and the pipeline check are kept.
* `test_m38_gates`: an M82 recipe-hunk block (7 hunks), undone before M79's, so the historical gate still sees its
  original source.
* `test_m78_standing`, `test_m77_naming_and_builds`: milestone M82, 26 blockers, B-26 after B-25; the earlier prefixes
  are kept.

The originals are kept in `m59-experimental/m82/tests-pre-m82/`.

## 3. Outside `tests/`

* `experimental/m63_loader/test_loader.py` and `experimental/m80_supervisor/test_supervise.py`: 22 passed, exit 0,
  run separately after the regression (`reports/m82-prov/loader-qual.log`).

## 4. Edits after the regression (documentation only)

No source, test, tool input or standing record consumed by a test changed after the run. Written afterwards:

* `TEST_RESULTS.md`: the M82 section.
* `X100T_M82_STOCK_RAW_BEHAVIOR.md`: S 16:9 and S 1:1 recorded as not shot (UNEXERCISED).
* `X100T_M82_REGRESSION.md`, `X100T_M82_SEAL.md`, `X100T_M82_HANDOFF.md` (new).
* `reports/m82-prov/loader-qual.log` (copy of the log above).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
