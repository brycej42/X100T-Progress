# X100T M86 — Final regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **3,983 passed, 0 failed, 0 skipped, exit 0.** VERIFIED in emulation and on the host.

## 1. Conditions

* **Image tested:** M86's proposed default, 307,576 bytes, with every build switch unset. BLACK framing, playback film icons and the photo record are on.
* **Alone:** no other emulator, build or test ran, and nothing else was written in the workspace.
* `python -X faulthandler -m pytest tests -q -p no:cacheprovider` under write guard 86 (`reports/m86_tools/regress.sh`).
* **Output:** `reports/m86-prov/final/`. 956.74 s. Files recorded before the run: 237,490.

## 2. Inventory

| | Tests |
|---|---:|
| M85 final | 3,752 |
| Removed | **0** |
| `test_m86_evidence.py` | +39 |
| `test_m86_classifications.py` | +37 |
| `test_m86_b27_identity.py` | +31 |
| `test_m86_film_roll_model.py` | +27 |
| `test_m86_opt_in_builds.py` | +24 |
| `test_m86_instruments.py` | +22 |
| `test_m86_menu_models.py` | +22 |
| `test_m86_companion_phone.py` | +9 |
| `test_m86_raw_conversion.py` | +8 |
| `test_m86_regression_audit.py` | +4 |
| `test_m85_blocker_database.py` (one more blocker record) | +8 |
| **M86 final** | **3,983** |

Lists: `reports/m86-prov/inventory/m86-final-nodes.txt` and `compare-m85-m86-final.json`.

## 3. Faults and mutations

* **Emulator faults: 79, all handled, none unexplained.** Every one falls in the same test and at the same place as in M85's run.
* **Input mutations: 0.** The run changed 32 files: 3 of its own outputs, 24 test programs and fixtures that the tests build, and 5 temporary files. The
  sources of all host test programs are unchanged.
* Taylor Chapman's 27 engine files and the 7 tone-effect files are unchanged. the private upstream repository checkout has the same status as in M85's record.

## 4. Loader and supervisor, run separately

**22 passed, exit 0** (`reports/m86-prov/loader-supervisor.log`).

## 5. After the regression

* **Seals m69 to m85:** 17 checked again, 0 bad, 0 missing (`reports/m86-prov/baseline/seals-after.json`).
* **Protected files:** all 74,307 files protected at the end of M85 are unchanged in content and time (`reports/m86-prov/archive/since85-after.json`).
* **Firmware, approved emulator and builds 4 to 12:** hashes match.
* **Files changed since M85's seal:** 22, all M86's own edits to sources, tests and standing documents.

Five files were edited afterward, in comments only: they named two reports by their old titles (`irq_stack.py`, `m86_tools/__init__.py`,
`test_m85_blocker_database.py`, `test_m85_film_roll_model.py`, `test_m86_regression_audit.py`). The three test files and the tests of the
strict readers were run again: 84 passed. The standing documents and their tests were then finished: 132 passed (`reports/m86-prov/standing-rerun.log`).

| # | Question | Class |
|---|---|---|
| 77 | What did the final regression run? | VERIFIED (3,983 passed, 0 failed, 0 skipped) |
| 78 | Do the loader and supervisor pass? | VERIFIED (22 passed) |
| 79 | Were there unexplained faults? | VERIFIED (none; 79 handled) |
| 80 | Were inputs changed? | VERIFIED (0 mutations) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
