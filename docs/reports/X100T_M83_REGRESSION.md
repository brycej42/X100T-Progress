# X100T M83 — Regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-18.

* **Command:** `sh reports/m83_tools/regress.sh reports/m83-prov/final`.
* **Environment:** the approved environment (`env.sh` + `fork_env.sh`), with every switch unset (`X100T_THUMB`,
  `X100T_PLAYBACK`, `X100T_RAF_GEOMETRY`, `X100T_SMOOTH_SKIN_LEVEL`, `X100T_FX_DEFINES`). Run alone, with faulthandler
  on, under the M83 write guard (`X100T_WRITE_GUARD=83`).
* **Isolation:** no emulator job ran, and no workspace file was edited, during the run.
* **Console log:** outside the workspace, `m59-experimental/m83/final-regress-4.log`.

## 1. Result

Started 2026-12-18 16:54:01; `regression.done` 17:31. Output in `reports/m83-prov/final/`.

| Check | M83 | M82 |
|---|---|---|
| pytest (`pytest.log`) | **3,687 passed, 0 failed, 0 skipped**, exit 0 | 3,626 passed |
| Time | 948.15 s | 894.88 s |
| Handled faults (`faults.txt`) | **78** | 79 |
| Freeze (`freeze-categories.txt`) | 125,788 immutable inputs: **0 mutations, 0 unexpected** | 120,842: 0, 0 |
| Differences, all classified | 23 generated test outputs, 5 temporary working files, 1 generated test fixture, 3 run outputs | 23, 5, 0, 3 |
| Harness sources | 19 checked, all unchanged | — |
| Taylor's sealed files (`taylor-check.txt`) | 27 of 27 unchanged | — |
| Tone-effects engine (`tone-check.txt`) | 7 files listed, none changed | — |
| Jake's checkout (`jake-status.txt`) | status identical to `records/m82-end` (HEAD `<private rev>`…) | — |

**Faults.** The per-test distribution and the innermost frames match M82's except for one test:
`test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` has 10 (M82: 11), so `exr2.py:853 run` has 40 (41).
That is the known stock boot variation between ten and eleven for this test. Every other test has M82's count, and
no new test or frame appears. One thread throughout.

**The fixture.** `reports/parser-host/case.jsn` is the input the parser-host tests write before each parse
(`test_parser_host`, `test_card_discovery`, `test_m79_vignette_native`). Its final bytes are the last case written, so
a run that starts from a file another test run left ends with other bytes. M82's run ended with the bytes it started
with. The categorizer's rule for that path (M82's `freeze_categories.py`) classifies it.

**Count.** 3,626 + 61 = 3,687, with 0 removed:
- `tests/test_m83_evidence.py`, 15;
- `tests/test_m83_partial_recipes.py`, 17;
- `tests/test_m83_write_guard.py`, 29.

## 2. Earlier attempts (kept, not counted)

All three are kept in `m59-experimental/m83/attempts/`. Each final run started from an empty
`reports/m83-prov/final`.

- **`final-killed-1`** (2026-12-17 03:12): stopped when the shell that ran it was terminated, about 5% into pytest.
  Its pytest log has no `exit` line, there is no after-freeze, and no test had failed.
- **`final-stopped-2`** (2026-12-18 16:01): stopped by me at 16:03, by process id, during its first freeze, before
  pytest started. A draft review had found standing records that tests read still saying two things that were wrong:
  - B-15's unblock condition was still M75's, which M83 had met;
  - a custom slot holding a partial recipe was called host-tested only, but m83-b26-fav had selected favorite C2
    natively.
  They were corrected, and the standing-record tests were rerun before the final run.
- **`final-stopped-3`** (2026-12-18 16:09): stopped by me at 16:12, by process id, again during its first freeze and
  before pytest. A check of the answers against the prompt's Track B found playback evidence it asks for that M83 had
  not produced:
  - M81's RESIZE set on the proposed default image (3 of 10 rerun);
  - PROTECT on a stock photograph, and removing protection;
  - malformed files with a foreign image identity or a missing RAW pair;
  - mixed cards with FINE+RAW pairs, ULTRAFINE, RESIZE and CROP output, per-frame menus and a stock power-off.
  That evidence was produced and pinned in `tests/test_m83_evidence.py` (X100T_M83_NATIVE_PLAYBACK.md) before the final
  run. The exit status 255 reported for the stopped task is the kill, not a test result.

## 3. Earlier M83 suite runs (not the final regression)

| Run | Scope | Result |
|---|---|---|
| `m83/pre1.out` | `-m "not boots"`, guard on | 3,616 passed, 56 deselected, 0 failed (1,354 s) |
| `reports/m83-prov/thumb/thumb-regress.log` | whole suite with `X100T_THUMB`, guard on; emulator jobs running in parallel | 3,678 passed, 0 failed (1,465.8 s), 79 handled faults |

## 4. M83 corrections

Each corrected historical test carries an "M83 correction" annotation with its specific reason. None removes or weakens
a check:

- **`test_m38_gates`.** An M83 recipe-hunk block (7 hunks, generated from the sealed M82 file by
  `reports/m83_tools/hunks.py`) is undone before M82's, so the historical gate still sees its original source (B-26).
- **`test_m79_vignette_native`.** `tone_effects` is read as FujiMod's comma list, so "vignette weak, rolloff strong"
  now applies VIGNETTE WEAK (1) and stays partial. The other texts keep their expectations (B-26).
- **`test_m77_naming_and_builds`.** The standing blocker database is now M83's. Its count (26) and the positions of
  B-18 to B-20 are unchanged; B-26 is resolved.

The originals are kept in `m59-experimental/m83/pre-m83/`.

## 5. Outside `tests/`

`experimental/m63_loader/test_loader.py` and `experimental/m80_supervisor/test_supervise.py`, run separately after the
regression under the M83 write guard: **22 passed**, exit 0, in 12.67 s (`reports/m83-prov/loader-qual.log`). M82: 22
passed.

## 6. Edits after the regression (documentation only)

Before the seal, `find -newer reports/m83-prov/final/regression.done` listed every workspace file changed after the
run, outside the run's own output directory:

- `X100T_PROGRESS.md` and `TEST_RESULTS.md`: the M83 sections appended.
- `CLAUDE_HANDOFF.md`: line endings restored to LF, the form sealed in `m82-end`. The text is unchanged: M82's sealed
  bytes are an exact prefix, followed by the 27-line M83 section written before the run.
- `reports/m83-prov/loader-qual.log`, the separate loader and supervisor run (§5). Its pytest temporary directories are
  in `tmp/pytest-of-bryce/pytest-343/`, outside the seal.
- `reports/m83-prov/archive/after.json`, `compare-before-after.txt` and `seals-after.json`
  (X100T_M83_ARCHIVE_PROTECTION.md).

The 17 `X100T_M83_*.md` reports were published after that list, by `reports/m83_tools/publish_reports.py`.

No test reads any of these files:

- tests name these documents only in comments, docstrings or write-guard policy cases;
- `test_m69_seal_snapshot.py` writes its own `TEST_RESULTS.md` in a temporary directory.

No source, test, tool or standing record that a test consumes changed after the run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
