# X100T M85 — Final regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-20. **3,752 passed, 0 failed, 0 skipped, exit 0 (VERIFIED in emulation and on the host).**

## 1. Conditions

* **Frozen default:** Thumb-2 for the four SIZE_OPTIMIZED files and playback hooks on, 306,428 B, unchanged in M85. Every
  opt-in switch is unset: `X100T_FRAMING`, `X100T_THUMB`, `X100T_PLAYBACK`, `X100T_RAF_GEOMETRY`, `X100T_FX_DEFINES`,
  `X100T_SMOOTH_SKIN_LEVEL` and `OZ_COLD`.
* **Alone:** no other job or queue ran. All runner processes were checked stopped before the start, and nothing was
  written inside the workspace while it ran.
* `python -X faulthandler -m pytest tests -q -p no:cacheprovider` under the M85 write guard (`X100T_WRITE_GUARD=85`), by
  `reports/m85_tools/regress.sh`. That script was copied from M84's: freeze, pytest, freeze, compare and categorize, then
  the post-regression checks.
* **Output:** `reports/m85-prov/final/`. Timing: 945.81 s (0:15:45). Freeze before: 229,409 files.

## 2. Inventory

| | Tests |
|---|---:|
| M84 final | 3,699 |
| removed from `test_m84_framing.py` | −10 |
| `test_m85_framing.py` (new) | +13 |
| `test_m85_blocker_database.py` (new) | +23 |
| `test_m85_film_roll_model.py` (new) | +27 |
| **M85 final (collected and passed)** | **3,752** |

* **Removed:** 5 functions, 10 collected tests, which tested M84's framing routine that M85 removed with the hook move:
  * the eight-site check;
  * the narrowing parametrized over six ratios;
  * the LCD/finder windows;
  * the JPEG shape;
  * the no-ratio check.

  The original text is in `m59-experimental/m85/attempts/test_m84_framing.before.py`. The two stock-table tests
  remain, with an annotation.
* **Corrected (annotated, counts unchanged):**
  * `test_m77_naming_and_builds.py`, `test_m78_standing.py` and `test_m83_evidence.py`: 28 register records;
  * `experimental/m63_loader/test_loader.py`: build 11 registered, so the unknown build is '12'.

## 3. Faults, mutations and seals

* **Handled emulator faults:** 79 faulthandler reports from emulated board runs, all handled; every test passed. The
  distribution per test and innermost frame equals **M82's final regression exactly**. Against M84's 78, the one
  difference is `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` with 11 reports (innermost
  `exr2.py:853 run`). Alone afterwards, it passed with 10 twice. That count varies between 10 and 11 in whole-suite runs.
* **Input mutations: 0.** Raw differences were 31: the 3 run outputs, 23 regenerated host binaries and objects
  (GENERATED TEST OUTPUT) and 5 temporary working files. Every harness source is unchanged.
* **Taylor files:** 27/27 sealed and unchanged. Tone effects: 7 listed, unchanged. Jake's checkout status is identical
  to `records/m84-end`; HEAD is `<private rev>`.

## 4. Loader and supervisor (separately)

`experimental/m63_loader/test_loader.py` and `experimental/m80_supervisor/test_supervise.py`: **22 passed, exit 0**
(`reports/m85-prov/loader-supervisor.log`).

## 5. After the regression

These changes touched documentation and evidence, not code:

* The blocker register gained a B-10 evidence line and was regenerated; its 23 tests passed.
* The standing documents were updated.
* The standing set was rerun: m26, m36, m69, m83 write guard, m78, m38, m77 and the register, **109 passed**
  (`reports/m85-prov/standing-after-docs.log`).

## 6. Not covered

The final regression qualifies the frozen default only. It does not cover:

* the framing image, which has its own tests and runs (X100T_M85_FRAMING.md);
* the -Oz candidate;
* build 11, which is experimental and opt-in.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
