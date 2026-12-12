# X100T M77: regression reconciliation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Baseline (§2)

All eight snapshot seals m69-end through m76-end verify (`reports/m77-prov/baseline-verify.txt`):

- every file present;
- 0 changed and 0 missing;
- m76-end: 9,427 entries, `sources.sha256` `e19aab6f...4b512`.

The live tree's drift from m76-end is 0 changed and 0 missing.

| Identity | Value | Result |
|---|---|---|
| Firmware | 53,086,984 B, `8c84b29e...3dd3d` | verified |
| Approved emulator | `bd5b709e...0ada8`, 130,189,824 B | verified |
| Runtime correction | `1df1d8e8...dbddc` | unchanged |

## The 17th test (§3)

- **M76 reported** 3,499 tests, 17 more than M75's 3,482. Only 16 of them were identified, all in `tests/test_m76_text_entry_and_aspects.py`.
- **The 17th** is `tests/test_m46_menu_architecture.py::test_page_groups_are_empty_shooting_side_slots[21]`.
  - The test is parametrized over `fx_menu.PAGE_GROUPS`.
  - M76 appended group 0x15 (the text page), so the parameter list grew by one.
- **No other test file changed between the seals** apart from the M76-corrected ones (`reports/m77-prov/collect-m75-changed*.txt`, `collect-m76.txt`).

## Freeze categories (§4)

`reports/m77_tools/freeze_categories.py` classifies every difference between the freeze snapshots into named categories. Each category names the writing test and its sources. Nothing is excluded by directory: a difference no rule names is UNEXPECTED.

| Category | Meaning |
|---|---|
| IMMUTABLE INPUT | any change here is a mutation |
| GENERATED TEST OUTPUT | host-harness executables and objects rebuilt by a named test from `tests/host/*.c` |
| GENERATED TEST FIXTURE | the parser host's per-call input |
| TEMPORARY WORKING FILE | per-process film-UI thunks |
| RUN OUTPUT | the regression's own directory |
| UNEXPECTED | anything else |

**Applied to M76's final regression:** 0 unexpected and 0 mutations (`reports/m77-prov/m76-freeze-categories.json`).

## Seal output isolation (§5)

`src/x100t_dev/seal_snapshot.py`:

- **Builds the seal in `<seal>.partial`** and renames it only when complete.
- **Refuses as inputs:**
  - files inside the seal or its staging directory;
  - the process's own stdout and stderr;
  - any named output;
  - any file whose size or modification time changes while it is being archived.

**Tests:** `tests/test_m77_seal_isolation.py` (14). They use disposable fixtures with `.log`, `.out` and arbitrary names, including a log opened by the shell's redirection before the file list is built. No earlier seal was modified.

## Final regression (§45-§46)

Run alone (`reports/m77_tools/regress.sh`, output `reports/m77-prov/final`): `python -X faulthandler -m pytest tests -q -p no:cacheprovider`.

| Fact | M76 | M77 |
|---|---|---|
| Result | 3,499 passed | **3,521 passed**, 0 failed, 0 skipped, exit 0, 844.88 s |
| New tests | — | 22: 14 in `test_m77_seal_isolation.py`, 8 in `test_m77_naming_and_builds.py`; none removed (`collect-m77.txt` against `collect-m76.txt`) |
| Handled faults | 78 | 79, one distinct thread. The extra one is in `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` (11 against 10), the same count M74 recorded for that test (M74 total 79). |
| Correction activation lines / fatal errors | 0 / 0 | 0 / 0 |
| Immutable mutations | 0 | **0**; unexpected 0 |
| Generated outputs | — | reported separately: 20 GENERATED TEST OUTPUT (host executables and objects), 1 GENERATED TEST FIXTURE (`reports/parser-host/case.jsn`), 3 RUN OUTPUT |
| Protected Taylor and halation files | unchanged | 27 of 27 equal to records/m76-end |
| Jake's checkout | — | status identical to records/m76-end (HEAD `<private rev>`, read with read-only git) |

The experimental loader's own tests (`experimental/m63_loader/test_loader.py`, outside `tests/`) pass separately, with the M77 tests (56 passed).

## Pins M77 corrected

Each correction carries an M77 comment, and the pre-change copies are in `reports/m77-prov/pre-change/`.

- **`tests/test_m76_text_entry_and_aspects.py`, the page title:** RENAME RECIPE becomes NAME RECIPE.
- **The same file, the blocker pin:** M76 asserted that the last three ids were B-15..B-17. It now asserts that the first seventeen are B-01..B-17 in order, which is stronger, because M77 appends B-18 and B-19.
- **`tests/test_m38_gates.py`:** the M77 recipe hunks (10) are undone before the M76 ones.

No other assertion changed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
