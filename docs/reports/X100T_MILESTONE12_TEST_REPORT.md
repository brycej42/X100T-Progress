# X100T milestone 12 test report

*FujiMod by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Emulator and host only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## After enabling sixteen card films by default

Gate 4 approved by Bryce Joles (visual review). Final suite on the default build: **1,320 passed, 0 failed, 0 skipped** (`reports/pytest-m12-default-final.log`, 170.69 s); smoke 1,264 passed, 56 deselected; tiers replay 850, host 286, static 128, boots 56; 0 tests without assertions. Rerun set: 17 fresh boots (surfaces and 8 lifecycle runs with 36 checkpoint restores; 8 uninterrupted effects runs, of which 4 were launched with missing flags and 2 are four-film controls): every lifecycle step and shot equals qualification, 128 surface panels pixel-identical, 6 effects JPEGs byte-identical. Code: adapter 5,420 bytes, effects image 270,048 bytes. Details `X100T_M12_DEFAULT_ENABLEMENT.md`. The sections below are the qualification issue of this report.

## Baseline (reproduced at the start)

| Item | Value |
|---|---|
| Suite at start | 1,285 passed, 0 failed, 0 skipped, 170.84 s (`reports/pytest-m12-baseline.log`) |
| Firmware | SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d`, verified |
| Sources | Identical to milestone 11's end record (`records/m12-start/sources.sha256` = `records/m11-end/sources.sha256`, 504 files) |
| Reference checkout | `HEAD `<private rev>`, status unchanged; `origin/main` moved from `<private rev>` (m11 end) to `<private rev>` (m12 start) without any Git operation of ours; cause not inferred |

## Final suite: 1,314 passed, 0 failed, 0 skipped

`reports/pytest-m12-final.log`, 171.15 s. Smoke (`-m "not boots"`): 1,258 passed, 56 deselected, 110.51 s (`reports/pytest-m12-smoke.log`).

| Tier | Tests | Milestone 11 |
|---|---|---|
| Recorded-run replay | 844 | 824 |
| Host compiled code | 286 | 282 |
| Static and unit | 128 | 123 |
| Fresh emulator boot | 56 | 56 |

Inventory `reports/test-inventory.json` (log `reports/test-inventory-m12.log`): 1,314 collected, 0 without assertions.

New this milestone (+29): 5 static icon tests (`test_block_numerals_are_the_default_style`, 4 hard-pair cases in `test_card_film_icons.py`; the existing geometry tests now count from the active font), 4 host shuffled-order discovery tests (`test_card_discovery.py`), 20 replays (`test_m12_records.py`). Tiers are exclusive. No test bypasses its assertions; a replay whose record is missing skips and is reported as a skip.

## Negative controls

| Control | Expected | Result |
|---|---|---|
| Capture without restore, K=0 and K=3 (`sa0`, `sa3`) | Still crash | Crashed, exit 139 (REPRODUCED CRASH) |
| Different references (`cf-203`/`cf-provia`, `cf-200`/`cf-201`, `cf-200`/`cf-203`, `cf-201`/`cf-provia`) | Differ | 35.1 M to 42.1 M differing pixels |
| `l-gone` shot against the card film it replaced (`cf-203`) | Differs | 35.1 M px |
| Effects off (`fx-none`) | Pass costs almost nothing | ≤ 500,000 instructions per pass |
| Duplicated ID 215 in the picker | Not offered | `l-bad` failed in the runner on `film:39`: the guest correctly did not offer it |
| Icons of different numbers | Differ | 16 of 16 distinct on 7 surfaces |

## Emulator work outside pytest

| Set | Fresh boots | Checkpoint restores | Result |
|---|---|---|---|
| Q renders (segments, blocks) | 2 | 32 | 16 of 16 each; pair table `q-pairs.json` |
| Seven-surface renders (blocks) | 1 | 16 | 16 of 16 distinct on 7 surfaces |
| Lifecycle | 10 | 20 | 9 runs complete; `l-bad` ended on a runner error (film not offered, correct guest behavior); 8 shots equal references at 0 px |
| Effect cost | 2 | 0 | 3 passes each, uninterrupted |
| Crash boundaries | 6 | 4 | 4 restored runs survived; 2 settle-only controls crashed |
| Menu cost | 3 | 0 | Four against sixteen within 0.8 %; one runner error (one-film card) |
| **Total** | **24** | **72** | |

Plus the start and final suites (each includes 56 fresh-boot tests) and the smoke run.

## Evidence classes

Fresh execution this milestone: everything in the table above and both suites. Recorded evidence reused: milestone 10/11 references `cf-200`, `cf-201`, `cf-203`, `cf-provia` and the milestone 11 crash records (unchanged). Checkpoint-restored runs are marked in their own records.

## Corrected during the milestone

- `m12_life_compare.py` first compared the card's first photo for later shots (41.8 M px for `l-bad2`'s second shot); fixed to each shot's newest photo, result 0 px.
- Milestone 11's icon boxes clipped the block numerals' leading digit; boxes re-derived, the icons themselves were whole.
- The crash was believed to accumulate during switching (milestone 11); a restore before any switch prevents it, so it originates by the end of boot and install (`X100T_M12_HOST_CRASH_INVESTIGATION.md`).
- Updated icon tests counted seven-segment strokes after the block default; they now count from the active font.

## Workspace integrity (end, `records/m12-end/`)

| Item | Value |
|---|---|
| Reference checkout `HEAD` | `<private rev>`, unchanged |
| Tracked status, submodules | Identical to `records/m12-start` |
| Files outside `.git` changed since baseline | 0 (uncapped scan `compare_full.ps1`; 450,149 files; 1,576 differences, all inside `.git`) |
| `origin/main` | `<private rev>` at start, `<private rev>` at end. We ran no fetch, pull or other network Git operation; the cause is not inferred |
| Development sources | 519 files hashed (`sources.sha256`); 30 added or changed since the start, listed in `source-changes.txt`; no source removed |
| Firmware | `8c84b29e…f3dd3d`, unchanged (`firmware.sha256`) |
| Generated artifacts | `reports/m12-icons`, `m12-life`, `m12-fx`, `m12-crash*`, `m12-menu`, logs; all in the workspace, none in the reference checkout |
| Commits, pushes, installable images | None |

Note: the end record used `git status` and `git submodule status`, read-only for tracked content but able to refresh `.git/index` stat data, as in earlier milestones' records. Next time use `git --no-optional-locks status`.
