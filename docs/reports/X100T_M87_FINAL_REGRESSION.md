# X100T M87 — Final regression

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-24. **4,226 passed, 0 failed, 0 skipped, exit 0.** VERIFIED in emulation and on the host.

## 1. Conditions

* **Image tested:** the proposed default itself, 311,529 bytes, built with -Oz, every build switch unset.
* **Alone:** no other emulator, build or test ran, and nothing else was written in the workspace.
* `python -X faulthandler -m pytest tests -q -p no:cacheprovider` under write guard 87 (`reports/m87_tools/regress.sh`).
* **Output:** `reports/m87-prov/final/`.
* **Two earlier starts do not count.** The app closed at 51% of the first, kept in `reports/m87-prov/final-interrupted/`. The second was stopped in its opening file check to
  finish more trials. This run began from zero.

## 2. Inventory

| | Tests |
|---|---:|
| M86 final | 3,983 |
| Removed or renamed | **0** |
| `test_m87_evidence.py` | +86 |
| `test_m87_framing.py` | +70 |
| `test_m87_shooting.py` | +46 |
| `test_m87_settings_file.py` | +25 |
| `test_m87_phone_copy.py` | +5 |
| `test_m85_blocker_database.py` (two more records) | +8 |
| `test_m46_menu_architecture.py` (new rows) | +2 |
| `test_m86_opt_in_builds.py` (one more build) | +1 |
| **M87 final** | **4,226** |

Lists: `reports/m87-prov/inventory/m87-final-nodes.txt` and `compare-m86-m87-final.json`. Tests that count rows, pages, bytes or blocker records were corrected to the
new numbers and marked "M87 correction". No comparison was loosened. 1,002 s for the tests, 42 minutes with both file checks.

## 3. Faults and mutations

* **Emulator faults: 78, all handled, none unexplained.** They fall in the same ten tests as M86's 79. One test (`test_card_and_sweep.py`) raised 10 instead of 11,
  as it also did before M86.
* **Changed files: 32 rebuilt or temporary files and the run's own 3 outputs.** No source, test, input, record or earlier evidence changed.
* **What the check itself reported:** 3 changed inputs and 1 unexpected file. All four are test programs that new M87 tests compile on each run
  (`host-framing`, `host-settings`, `host-shooting`, `phone-host`); the check, written for M82, does not know their folders. `reports/m87_tools/freeze_check.py`, added after
  the run, built each again: code and data are identical. One matches its bytes from before the run exactly once the build time is put back. The other three contain
  random build names, so for them only the hash from before the run remains.
* Taylor Chapman's 27 engine files and the 7 tone-effect files are unchanged. the private upstream repository checkout has the same status as in M86's record.
* Peak memory was not measured during this run. Working memory and stacks are in X100T_M87_MEMORY.md and X100T_M87_TASK_STACK.md.

## 4. Loader and supervisor, run separately

**23 passed, exit 0** (`reports/m87-prov/loader-supervisor.log`). M86 had 22.

## 5. After the regression

* **Seals m69 to m86:** 18 checked again, 0 bad, 0 missing (`reports/m87-prov/baseline/seals-after.json`).
* **Protected files:** all 76,056 are unchanged in content and time since the start of M87. The run folders of older milestones (11,315 files) are compared by size and time only.
* **Firmware, approved emulator and builds 4 to 12:** hashes match (`identity-after.json`).
* **Edited afterward:** only the check named above, the reports and the standing documents. No tested source or configuration changed.

| # | Question | Class |
|---|---|---|
| 86 | What did the final regression run? | VERIFIED (4,226 passed, 0 failed, 0 skipped) |
| 87 | Do the loader and supervisor pass? | VERIFIED (23 passed) |
| 88 | Unexpected faults or changed inputs? | VERIFIED (none unexplained; four rebuilt test programs, section 3) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
