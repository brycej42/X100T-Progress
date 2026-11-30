# X100T milestone 11 test report

*FujiMod by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing and development by Bryce Joles.*

2026-11-11. Emulator and host only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## Baseline

| Item | Value |
|---|---|
| Suite at start | 1,239 passed, 0 failed, 0 skipped, 192.97 s; inventory identical to milestone 10's (`reports/test-inventory-m11-baseline.json`) |
| Firmware | SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d`, verified |
| Sources | Unchanged since milestone 10's end record (`records/m11-start/sources.sha256`) |
| Mod image at start | 270,016 bytes, `cde8e702…`; adapter `3196e658…` |
| Media | `build7` NAND `b99e66ed…`, card `92309395…`; `same.json` `4943befe…`; `cap16.json` `c0798a79…` |
| Reference checkout | `HEAD `<private rev>`, status unchanged, 0 differences outside `.git` (full scan) |

## Final suite: 1,285 passed, 0 failed, 0 skipped

`reports/pytest-m11-final.log`, 168.92 s. Smoke: 1,229 passed, 56 deselected, 110.57 s.

| Tier | Tests |
|---|---|
| Recorded-run replay | 824 |
| Host compiled code | 282 |
| Static and unit | 123 |
| Fresh emulator boot | 56 |

New: 29 icon-geometry tests (`test_card_film_icons.py`, static), 17 replays (`test_m11_records.py`). Tiers exclusive; 0 tests without assertions.

## Emulator work outside pytest

| Set | Fresh boots | Result |
|---|---|---|
| Crash investigation | 19 | 10 crashed by design (the defect), 6 survived through a restore, 3 ended on harness errors in my scripts (profiling unavailable, a failed edit) |
| Fresh-card saves and their boots | 16 | All as expected |
| Sixteen-slot icons | 28 (16 final, 12 of a first version kept as evidence) | Final: 16 of 16 distinct on 7 surfaces |
| Directory bound | 2 (+1 card the tool could not build) | Films found after 66 and 300 other files |
| Stress | 5 | 117 switches, 5 shots equal to references |
| SD fault | 1 | Stops at stock's buffer-port read |
| First-save power cuts | 10 | Never a partial record |
| Checkpoint restores | 34 in stress, plus the crash comparisons | Digest checked on each |
| Stock-only boots | 0 | |

Final image: 270,016 bytes, SHA-256 `2f41a793c03ab11c…` (milestone 10's plus the walk bound).

## Withdrawn or corrected conclusions

| Earlier statement | Correction |
|---|---|
| Parallel runs crashed at board construction (this milestone, early) | Those traces are handled exceptions; the crashes were later, in the shot |
| Memory pressure causes the crash | A solo run crashes at the same instruction with 1 GB in use |
| Milestone 10: fresh card leaves the nested menu open | Script artifact: the chosen value equaled the stored one |
| Size-proportional icon records | Five numbers drew nothing; all records now share one shape |

## Integrity

- Source edits happened only between batches: the walk bound and icon code changed after the batches that used the earlier code had finished.
- The emulator was not modified.
- No camera, no installable image.
