# X100T M84 — Final regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **3,699 passed, 0 failed, 0 skipped (943.98 s), exit 0. VERIFIED.**

## 1. How it ran

The run is the proposed default and the new default: no switches set, so Thumb-2 for the four files and playback hooks
on.

* It ran alone: no emulator job was running, and no other process of this work.
* It ran with `python -X faulthandler` and the M84 write guard (X100T_WRITE_GUARD=84).
* `reports/m84_tools/regress.sh` (copied from M83) wraps the run in a frozen-input check:
  1. M82's `freeze.py` before and after;
  2. the M38 comparison and the M82 categories;
  3. `post_regression.py` (copied from M83).

Output: `reports/m84-prov/final/`.

## 2. Attempt 1 (preserved)

The first run, from 19:18 on 2026-12-19, failed: 1 failed, 3,698 passed, in
`test_m82_smooth_skin.py::test_engine_is_linked_by_default`.

* **Cause:** that test checks a literal source-list line in `still_effects.py`. The M84 framing patch had appended the
  opt-in framing source after `smooth_skin_row.S`, which changed the line.
* **Fix:** the framing entry now comes before the SMOOTH SKIN pair. The test is unchanged, and the default image is
  unchanged because framing is off by default.
* **Preserved:** `m59-experimental/m84/attempts/final-regression-1`, with a README.

The run reported here is the repeat.

## 3. Inventory

| Item | Count |
|---|---|
| Collected | 3,699 |
| M83 baseline | 3,687 |
| New | 12 (`tests/test_m84_framing.py`) |
| Removed | 0 |
| Parameterized count changes | none |
| Corrected | 1: `test_m80_playback.py::test_playback_hooks_are_opt_in` → `test_playback_hooks_follow_the_default`, annotated. It now asserts the M84 default instead of opt-in; no assertion was weakened. |
| Passed / failed / skipped | 3,699 / 0 / 0 |

## 4. Faults, mutations, files

* **Handled emulator faults:** 78 faulthandler reports from emulated board runs, all handled; the tests passed. The
  distribution per test and innermost frame is identical to M83's final regression (78):
  * innermost frames: exr2.py:853 run 40, exr2.py:779 finish 20, harness_board.py:108 _assemble 18;
  * by test, for example test_capture fresh stock capture 19 and test_card_and_sweep fresh boot 10
    (`final/faults.txt`).
  * No unexplained fault.
* **Input mutations:** 0 (freeze categories).
* **Changed files:** 32 differences, all categorized:
  * 23 generated test outputs (the host harness executables);
  * 5 temporary working files (film-menu thunks, per process);
  * 3 run outputs;
  * **1 UNEXPECTED: `reports/framing-host/framing_host.exe`.** It is the host binary built by the new
    `tests/test_m84_framing.py` from `tests/host/framing_host.c`. M82's categorizer table predates that test, so the
    file is explained.
* **Copied engines:** Taylor's engines (27 files) and the VIGNETTE engine (7 files) are unchanged.
* **Jake's checkout:** HEAD `<private rev>`, origin/main `<private rev>`; status identical to records/m83-end (read-only git).
* **Peak resources:** not instrumented in this run. The machine had 16 CPUs and 15.2 GB RAM, and no other job ran.

## 5. Loader and supervisor

Run separately after the regression: `experimental/m63_loader/test_loader.py` and
`experimental/m80_supervisor/test_supervise.py`. 22 passed, exit 0 (`reports/m84-prov/loader-supervisor.log`).

## 6. Earlier regression in M84

Before the switch, with the intended default set explicitly (four Thumb files, playback on):

* 3,687 passed, 0 failed, 79 handled faults, M82's distribution (`reports/m84-prov/thumb/regress-D.log`);
* it ran concurrently with emulator jobs;
* it predates the framing test.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
