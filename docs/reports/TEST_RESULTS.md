# X100T test results

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Windows 11, Python 3.14.8, pytest 9.1.1. Unit tests passing does not mean a complete emulator boot.

## Update 2026-11-11, milestone 12 sixteen-film default: 1320 passed, 0 failed, 0 skipped

Log `reports/pytest-m12-default-final.log`, 170.69 s, default build with sixteen card films. Smoke: 1,264 passed, 56 deselected, 109.61 s. Tiers: replay 850, host 286, static 128, boots 56. New: 6 replays of the post-enablement runs. The boot tier boots stock firmware without the adapter; the default's functional check is the rerun set in `X100T_M12_DEFAULT_ENABLEMENT.md`.

## Update 2026-11-11, milestone 12: 1314 passed, 0 failed, 0 skipped

Log `reports/pytest-m12-final.log`, 171.15 s. Start: 1,285 passed, 170.84 s. Smoke: 1,258 passed, 56 deselected, 110.51 s. Tiers: replay 844, host 286, static 128, boots 56 (exclusive). New: 5 static icon tests, 4 host discovery tests, 20 replays. Details: `X100T_MILESTONE12_TEST_REPORT.md`.

## Update 2026-11-11, milestone 11: 1285 passed, 0 failed, 0 skipped

Log `reports/pytest-m11-final.log`, 168.92 s. Start: 1,239 passed, 192.97 s. Smoke: 1,229 passed, 56 deselected, 110.57 s. Tiers: replay 824, host 282, static 123, boots 56 (exclusive). New: 29 icon-geometry tests, 17 replays. Details: `X100T_MILESTONE11_TEST_REPORT.md`.

## Update 2026-11-10, milestone 10: 1239 passed, 0 failed, 0 skipped

Log: `reports/pytest-m10-final.log`, 177.03 s. Start of milestone: 1161 passed, 160.04 s (`reports/pytest-m10-baseline.log`). Smoke `-m "not boots"`: 1183 passed, 56 deselected, 118.92 s.

| Tier | Tests |
|---|---|
| Fresh emulator boot (`boots`) | 56 |
| Recorded-run replay (`replay`) | 807 |
| Host compiled code (`host`) | 282 |
| Static and unit | 94 |

Tiers are now exclusive (`X100T_TEST_INVENTORY.md`). New: 40 discovery host tests, 33 card film library replays, 5 checkpoint replays for the new build. Fresh modified boots completed this milestone: 57; unmodified stock: 2.

## Update 2026-11-10, milestone 09: 1161 passed, 0 failed, 0 skipped

Log: `reports/pytest-m09-final.log`, 168.66 s. Start of milestone: 1081 passed, 145.84 s (`reports/pytest-m09-baseline.log`). Smoke run `-m "not boots"`: 1105 passed, 56 deselected, 96.33 s (`reports/pytest-m09-smoke.log`).

| Kind | Count |
|---|---|
| New host parser tests | 57, `tests/test_parser_host.py` now 234: `stock_choices` and EV validation |
| New checkpoint tests | 13, `tests/test_board_checkpoint.py`: 8 host-fake refusal tests, 5 replays of the qualification |
| New transaction tests | 10, `tests/test_recipe_transactions.py`: fault stages and the final-build regression |
| Changed expectation | 1: `test_pending_keys_mark_partial`, because an empty `stock_choices` no longer marks a recipe partial |
| Checkpoint qualification | 23 checks over `q-final`, `b-final`, `x-final`, all passed |
| Fresh emulated boots, final image | 19 regression, 8 fault stages, 3 checkpoint runs |

Tiers and details: `X100T_MILESTONE09_TEST_REPORT.md`.

## Update 2026-11-10, milestone 08: 1081 passed, 0 failed, 0 skipped

Log: `reports/pytest-m08-final.log`, 145.74 s. Start of milestone: 1050 passed, 189.54 s (`reports/pytest-m08-baseline.log`). Smoke run `-m "not boots"`: 1025 passed, 56 deselected, 93.17 s (`reports/pytest-m08-smoke.log`).

| Kind | Count |
|---|---|
| New host parser tests | 22, in `tests/test_parser_host.py`, now 177; fuzz 199,522 runs |
| New Auto ISO tests | 9, `tests/test_auto_iso.py`: firmware reads, and replay of recorded runs |
| Fresh emulated boots, final build | 26 Auto ISO and rollback, 16 regression |
| Fresh emulated boots, earlier builds this milestone | 23 bisect and freeze probes, 4 register runs; their builds are recorded in each `run.json` |
| Fresh unmodified stock boots | 11 film-bank, 4 Auto ISO trace, 1 checkpoint probe |
| Recorded replay | Everything marked `replay`; it boots nothing |

## Update 2026-11-06, manual ISO: 1050 passed, 0 failed, 0 skipped

Log: `reports/pytest-iso-final.log`, 151.08 s. Start of milestone: 991 passed (`reports/pytest-iso-baseline.log`).

| Kind | Count | Notes |
|---|---|---|
| New host parser tests | 41 | In `tests/test_parser_host.py`, now 155, with 199,522 fuzz runs under ASan and UBSan |
| New ISO tests | 18 | `tests/test_iso_recipe.py`: firmware reads and replay of recorded runs. They boot nothing |
| Fresh emulated boots, final build | 80 | 76 in `reports/iso_batch2.py` and `iso_batch3.py`, 4 in `iso_batch4.py` |
| Fresh unmodified stock boots | 7 | `trace-d`, `sweep-d`, `dr-d`, `field-d`, `cancel-e`, `regs2-200`, `regs2-1600` |
| Stock references from before the final build | 20 | `i-s` runs, no recipe on their path |

The suite does not boot these runs. It replays their recorded results.

## Update 2026-11-06: 991 passed, 0 failed, 0 skipped

Log: `reports/pytest-master.log`, 144.87 s. Baseline in this workspace before this work: 865 passed, 0 failed, 0 skipped (`reports/pytest-workspace-baseline.log`). The first baseline run gave 850 passed, 7 failed, 8 errors, all from a missing `catalog\annotations.json`, fixed by copying `catalog`.

| New file | Tests | Evidence level |
|---|---|---|
| `tests/test_parser_host.py` | 114, including 199,522 fuzz runs under ASan and UBSan | Host only |
| `tests/test_recipe_groups.py` | 12 | Firmware reads, and recorded emulated runs |

Emulated comparisons are in `X100T_NATIVE_RECIPE_COVERAGE.md`. Many tests read recorded runs under `reports/custom-run`; passing them does not repeat those boots. No test ran on a camera.

## Update 2026-11-06, manual ISO: 1050 passed, 0 failed, 0 skipped

Log: `reports/pytest-iso-final.log`, 151.08 s. Start of milestone: 991 passed (`reports/pytest-iso-baseline.log`).

| Kind | Count | Notes |
|---|---|---|
| New host parser tests | 41 | In `tests/test_parser_host.py`, now 155, with 199,522 fuzz runs under ASan and UBSan |
| New ISO tests | 18 | `tests/test_iso_recipe.py`: firmware reads and replay of recorded runs. They boot nothing |
| Fresh emulated boots, final build | 80 | 76 in `reports/iso_batch2.py` and `iso_batch3.py`, 4 in `iso_batch4.py` |
| Fresh unmodified stock boots | 7 | `trace-d`, `sweep-d`, `dr-d`, `field-d`, `cancel-e`, `regs2-200`, `regs2-1600` |
| Stock references from before the final build | 20 | `i-s` runs, no recipe on their path |

The suite does not boot these runs. It replays their recorded results.

## Update 2026-11-06: 991 passed, 0 failed, 0 skipped

Log: `reports/pytest-master.log`, 144.87 s. Baseline in this workspace before this work: 865 passed, 0 failed, 0 skipped (`reports/pytest-workspace-baseline.log`). The first baseline run gave 850 passed, 7 failed, 8 errors, all from a missing `catalog\annotations.json`, fixed by copying `catalog`.

| New file | Tests | Evidence level |
|---|---|---|
| `tests/test_parser_host.py` | 114, including 199,522 fuzz runs under ASan and UBSan | Host only |
| `tests/test_recipe_groups.py` | 12 | Firmware reads, and recorded emulated runs |

Emulated comparisons are in `X100T_NATIVE_RECIPE_COVERAGE.md`. Many tests read recorded runs under `reports/custom-run`; passing them does not repeat those boots. No test ran on a camera.

## Workspace suite: 646 passed

```bash
python -m pytest -p no:cacheprovider -p no:faulthandler -c pytest.ini --confcutdir=. --rootdir=. tests -q
```

Log: `reports/pytest-final.log`. 79.21 s.

| File | Covers | Inputs |
|---|---|---|
| `test_input_setters.py` | Image reader, method-4, setter identity, audit | Firmware |
| `test_stock_film.py` | Table locator and X70 control, recipes, words, rendering | Firmware, recorded cfgdata |
| `test_leads_and_emulator.py` | Prior leads, film sweep results, two **fresh strict boots** | Firmware, corpus, recorded sweep |
| `test_recovered_c.py` | clang-compiled C against stock tables | Firmware |
| `test_added_and_preview.py` | Classic Negative model, spiral preview | Repo data, captured frame |
| `test_real_rec.py` | Packet, retained restart, bank upload, live film rendering | Recorded runs, two **fresh restarts** |
| `test_card_and_sweep.py` | Stock format, 11 films in real REC | Recorded runs, one **fresh restart with card** |
| `test_capture.py` | X70 comparison, JPEG validity, film effect | Recorded traces, one **fresh stock capture** |
| `test_mod_candidate.py` | Candidate classification and report | Recorded validation |
| `test_x100vi_films.py` | Recipe conversion, ranges, identity check | Hash-verified update, recorded metrics |
| `test_symbol_audit.py` | Corpus receipts, fresh location, setter evidence, 11-film JPEGs | Recorded reports |
| `test_film_port.py` | X100T film table shapes, setters, descriptor, no build output | Firmware, recorded check |
| `test_film_processing.py` | Hook comparison, film words, regression, model response | Recorded firmware-execution runs |
| `test_bracket.py` | Bracket stall evidence, slots, Fn, Q gap | Recorded runs, firmware bytes |
| `test_playback.py` | Refusal chain, display match, FilmMode, charge audit | Recorded runs |
| `test_power_cycle.py` | Shutdown, NAND byte, cold starts, no-adapter, interrupted saves | Recorded separate-process runs |
| `test_film_menu.py` | Native selection, custom, bracket, gain_b, Neutral | Recorded runs, firmware bytes |
| `test_clang_output.py` | ELF, relocations, instructions, branches | Built adapter |
| `test_clang_abi_harness.py` | Calling convention and layouts | **Harness**: stubs and fixtures, fresh each run |

Most film tests read recorded runs. The two bus tests, three restart tests and one capture test execute fresh strict boots each time.
With `faulthandler` enabled, access-violation logs appear during board construction, yet all tests existing at that point passed with exit 0.

## Milestone log

| Milestone | Code | Test | Result | Still blocking |
|---|---|---|---|---|
| Native build | `env.sh`, helpers | Module import, board run | Pass | None |
| Strict boot | `boot_probe.py` | Trace; fresh boot test | Pass; refusal at 477.6M is reproducible | Auto power-off path |
| Bus 1 mode 9 | `bus1_profile.py` | Fresh boot test | Pass; refusal moves to address 10 | Unknown chip |
| First start | `first_start.py` | Recorded run | UI 3 / system 3 only: BACK cancelled a page | Superseded by two-boot |
| Real REC | `two_boot.py` | Fresh restart tests | UI 3 / system 1; packet equals Jake's | No card |
| Film selection | `rec_sweep.py` | Sweep tests | 11 of 11 at UI 3 / system 1 | No progress record written |
| Stock card format | `card_format.py` | Format test | Revision 0→9, no faults | No file written yet |
| Half-press AE/AF | `shutter_probe.py` | Recorded run | Focus frame green, 4" / f2.0 | None |
| Stock capture | `capture_profile.py`, `shutter_probe.py` | Capture tests | Valid JPEG; X70 machine sequence | Borrowed sensor data |
| Film JPEGs | `film_capture.py` | Film effect tests | 11 films, 11 distinct | Sepia tint not rendered |
| Corpus verification | `corpus_verify.py` | Receipt tests | X100T and X70 complete | X70 kernels not exported |
| Jake's symbol location | `local_generator.py` | Reproduction tests | 609 same, 0 changed, 44 new | 170 unresolved |
| Setter audit | `setter_comparison.py` | Caller tests | 0 corrections contradicted | 10 corrections static only |
| Mod candidate | `mod_candidate.py` | Candidate tests | 4 verified, 11 corrected, 129 agree | 385 unconfirmed; 170 unresolved |
| film-sims build | `mod_emulator_build.py` | `test_film_port.py` | **Not built**: stops at 44-byte menu nodes | `X100T_MOD_BUILD.md` |
| Film bracket | `bracket_trace.py`, tracers | `test_bracket.py` | **Blocked before first frame**; structure, persistence and Fn done | `X100T_BRACKET_REPORT.md` |
| Native playback | `film_playback.py`, `playback_probe.py` | `test_bracket.py` | Bracket stall evidence, slots, Fn, Q gap | Recorded runs, firmware bytes |
| `test_playback.py` | 17 photos open; metadata safe | Provisional charge bank |
| Power cycle | `power_cycle.py` | `test_bracket.py` | Bracket stall evidence, slots, Fn, Q gap | Recorded runs, firmware bytes |
| `test_playback.py` | Refusal chain, display match, FilmMode, charge audit | Recorded runs |
| `test_power_cycle.py` | Clean shutdown, cold start, fallback, boot install | Local fork; X70 unmeasured chip values |
| Native film menu | `film_menu*.py` | `test_bracket.py` | Bracket stall evidence, slots, Fn, Q gap | Recorded runs, firmware bytes |
| `test_playback.py` | Refusal chain, display match, FilmMode, charge audit | Recorded runs |
| `test_power_cycle.py` | Shutdown, NAND byte, cold starts, no-adapter, interrupted saves | Recorded separate-process runs |
| `test_film_menu.py` | 6 added films by keys; 11 stock films unchanged | See `X100T_FILM_MENU_REPORT.md` |
| Processing adapter | `mod/`, `film_processing_*.py` | `test_film_processing.py`, `test_clang_*.py` | ETERNA and 4 others run; 11 stock films unchanged | Test-code selection; no color claim |
| ISP upload | `rec_film.py`, `rec_sweep.py` | Bank tests | Every upload equals shadow | None |
| Live film rendering | `film_live.py` | Frame tests | Plane changes with bank words | Host model; X70-fitted |
| Stock film model | `stock_film_model.py` | Execution comparison | 30/30 on 7 films | Gain table formula |
| Setter audit | `input_setters.py` | Audit test | 12 wrong, 11 corrected | `af_area_size_y` has no match |
| Recovered C | `recovered/film_path.c` | Compiled tables | Pass | Only three routines |
| Classic Negative | `added_films.py` | Model tests | Pass, host only | Firmware path |
| Spiral preview | `framing_preview.py` | Geometry test | Pass, simulated | Mod load path |

## Control checks

| Check | Result |
|---|---|
| Jake's extractor on X70 vs `recipes-srgb.json` | 14 of 14 films identical |
| Table locator X70 on X70 | 14 of 14 evidenced tables return themselves |
| Strict run vs Jake's recorded START MENU | UI/system 5/3 by 300M; ticks 833,466,930 vs recorded 843,980,624 |
| Prior research bundle v0.7 tests | 18 passed |
| X70 stock release control | Capture started; same machine transitions as X100T |

The tick difference is not explained. Both runs are strict START MENU states.

## Jake's repository tests: 56 passed, 3 failed

```bash
python -m pytest -q -p no:cacheprovider -p no:faulthandler --import-mode=importlib tools/bringup/test_graph.py tools/bringup/test_pipeline.py tools/bringup/test_progress.py emulator/test_film_jpeg.py emulator/test_film_dither.py
```

Log: `reports/repo-tests-1.log`.

| Failure | Assessment |
|---|---|
| `ModSourceInputs::test_missing_target_result_is_not_cached_after_target_is_created` | Not diagnosed. Returns an empty file list; a Windows path or git difference is likely |
| `ModSourceInputs::test_unselected_target_library_emits_identity_without_guessing_backend` | Same symptom |
| `test_film_jpeg.py::test_fdct_matches_camera_blocks` | Not diagnosed. Unknown whether environment or dependency versions cause it |

These failures are not caused by a source change: tracked files in both repositories are unchanged. The rest of Jake's test suite was not run.

## Not run

Stock walkthroughs, mod walkthroughs, a complete film-sims build, SD paths, and anything involving a camera.

## 2026-11-04: film bracketing and presentation

364 passed (`reports/pytest-film-ui.log`). This run covers the local X100T suite only. New files: `tests/test_film_bracket.py`, `tests/test_film_ui.py`. Most tests read recorded emulator runs. Jake's walkthroughs were not run.

## 2026-11-05: master assignment rerun

Rerun here, not carried over: see `reports/pytest-master.log`. New files: `tests/test_grain.py`, `tests/test_acros_boot.py`. `tests/test_film_ui.py` was updated for the new names, order and hidden Neutral. `test_all_runs_used_the_final_build` became `test_all_recorded_runs_used_one_build`, because the recorded runs use the six-film build and the adapter now has ten films. Local suite only; Jake's suites and walkthroughs were not run.

Latest full local rerun: 427 passed (`reports/pytest-master.log`). Added `tests/test_round_coverage.py`.

## 2026-11-05, nested menus

731 passed in 2,240 s (`reports/pytest-master.log`): the earlier 646, with two label tests updated for the nested names, and 85 new tests in `tests/test_nested_menus.py`. Evidence level: host and stock firmware under emulation. Nothing was run on a camera.

## 2026-11-05, C1–C7

807 passed (`reports/pytest-master.log`): the earlier 731, with two format tests updated for the version 2 record, and 76 new tests in `tests/test_custom_settings.py`. Evidence level: host and stock firmware under emulation. Nothing was run on a camera.

## 2026-11-06, film display, recipes and card films

865 passed (`reports/pytest-master.log`): the earlier 807 and 58 new tests in `tests/test_film_display_recipes.py`. Evidence level: host and stock firmware under emulation. Nothing was run on a camera.

## Update 2026-11-11, milestone 13: 1324 passed, 0 failed, 0 skipped

Log `reports/pytest-m13-final.log`. Baseline at start 1,320. New: 4 host static boot tests (`test_m13_boot_static.py`) verifying the DAT hashes, the one-word ROM-header difference and the loader vectors/error loops. Research milestone: no feature code changed. Details `X100T_MILESTONE13_FINAL_REPORT.md`.

## Update 2026-11-11, milestone 14: 1330 passed, 0 failed, 0 skipped

Log `reports/pytest-m14-final.log`. Baseline at start 1,324 (reproduced). New: 6 host negative controls (`test_m14_controls.py`) for the Phase B–F interval/overlap/constant/allocator checks and the checkpoint-rejection guarantee. Research milestone: no feature code changed. Details `X100T_MILESTONE14_FINAL_REPORT.md`.

## Update 2026-11-11, milestone 15: 1334 passed, 0 failed, 0 skipped

Log `reports/pytest-m15-final.log`. Baseline at start 1,330 (reproduced). New: 4 host controls (`test_m15_controls.py`) — effective-address provenance self-test, allocator-closure self-test, per-transfer cache-sequence checker, range-overflow non-wrap. Tiers: replay 850, host 300, static 128, boots 56 (boot tier runs stock firmware, not modified film code). No feature code changed. Details `X100T_MILESTONE15_FINAL_REPORT.md`.

## Update 2026-11-11, milestone 16: 1340 passed, 0 failed, 0 skipped

Log `reports/pytest-m16-final.log`. Baseline at start 1,334 (reproduced). New: 6 host controls (`test_m16_controls.py`, HOST SYNTHETIC) — effective-address dataflow, allocator triage, SD alias false pos/neg, DMA descriptor intervals, updater interruption, checkpoint digest rejection. Tiers: replay 850, host 306, static 128, boots 56 (stock firmware, not modified film code). No feature code changed. Details `X100T_MILESTONE16_FINAL_REPORT.md`.

## Update 2026-11-11, milestone 17: 1351 passed, 0 failed, 0 skipped

Log `reports/pytest-m17-final.log`. Baseline at start 1,340 (reproduced). New: 11 HOST SYNTHETIC adversarial controls (`test_m17_controls.py`) — interval-domain soundness (boundary/width, 32-bit wrap, and-mask, unknown-not-safe, bottom≠top, conservative join, widening), an independent decoder oracle cross-check, and candidate-hidden-in-arithmetic / scalar-false-positive / unknown-base fixtures. Tiers: replay 850, host 317, static 128, boots 56. No feature code changed. Details `X100T_MILESTONE17_FINAL_REPORT.md`.

## Update 2026-11-12, milestone 18: 1363 passed, 0 failed, 0 skipped

Log `reports/pytest-m18-final.log`. Baseline at start 1,351 (reproduced). New: 12 HOST SYNTHETIC controls (`test_m18_controls.py`) — independent witness checker (accept valid / reject corrupt/top/width-mismatch/malformed/reaching), interprocedural soundness (argument-base/call-clobber/no-fabricated-return), and mutation + metamorphic monotonicity. Tiers: replay 850, host 329, static 128, boots 56. No feature code changed. Details `X100T_MILESTONE18_FINAL_REPORT.md`.

## Update 2026-11-12, milestone 19: 1369 passed, 0 failed, 0 skipped
Full suite 1,369 passed in ~169s (+6 M19 host controls over M18's 1,363). Tiers: recorded-run replay 850, host compiled code 335, static and unit 128, fresh emulator boot 56. New: `tests/test_m19_controls.py` (6) — post-indexed coverage (the fixed soundness gap), mutable-load-is-TOP, no-writer≠immutable, full-width boundary. Film/effect source unchanged; prior JPEG qualification not rerun (not claimed). Independent witness checker: 500/500 M19 NO_OVERLAP witnesses accepted, corrupt rejected.

## Update 2026-11-12, milestone 20: 1406 passed, 0 failed, 0 skipped
Full suite 1,406 passed in ~261s (+37 M20 controls over M19's 1,369). Tiers: recorded-run replay 850, host compiled code 372, static and unit 128, fresh emulator boot 56. New: `tests/test_m20_oracle.py` (19 synthetic ISA-coverage cases for the encoding-level memory-effect oracle), `tests/test_m20_controls.py` (12: witness-checker-v2 corruption rejection + monotonic soundness), `tests/test_m20_census.py` (6: census accounting-complete, oracle independence, 0 definite overlap on slice, MAY_OVERLAP preservation, record-level population conservation). Film/effect source unchanged; prior JPEG qualification not rerun (not claimed). Note: a first suite run was interrupted mid-way (exit 4, no traceback, ~46%); the clean re-run passed 1,405. Witness checker v2: 2,000/2,000 M20 + 500/500 M19 NO_OVERLAP witnesses accepted, corruptions rejected.

## Update 2026-11-12, milestone 21: 1420 passed, 0 failed, 0 skipped
Full suite 1,420 passed in ~240s (+14 M21 controls over M20's 1,406). Tiers: recorded-run replay 850, host compiled code 386, static and unit 128, fresh emulator boot 56. New: `tests/test_m21_effect_census.py` (8: end-to-end oracle enumeration with no silent drops, undecodable-havoc soundness, one-to-many effect expansion, overlap soundness, 0-definite preservation, 40,827 blind-spot closure, 645,926 site-total) and `tests/test_m21_tracker.py` (6: two versioned snapshots, 71 legacy rows, allowed statuses, no VERIFIED_OFFLINE-from-X70, distribution BLOCKED_PHYSICAL, reported-not-fabricated). Film/effect source unchanged. Witness checker v2: 2,000/2,000 M21 + 2,000/2,000 M20 + 500/500 M19 NO_OVERLAP witnesses accepted, corruptions rejected.

## Update 2026-11-12, milestone 22: 1433 passed, 0 failed, 0 skipped
Full suite 1,433 passed in ~248s (+13 M22 controls over M21's 1,420). Tiers: recorded-run replay 850, host compiled code 399, static and unit 128, fresh emulator boot 56. New: `tests/test_m22_effect_records.py` (7: effect conservation single+block, block child-offset stride, effect-level overlap soundness, full-census 0-definite + conservation, effect-witness accept, effect-witness corruption reject, monotonicity) and `tests/test_m22_tracker.py` (6: fetched 115-task count, two snapshots, 115 current count, allowed statuses, no-feature-verified-without-proof, provenance-labeled). Film/effect source unchanged. Effect-level witness checker: 2,000/2,000 accepted, corruptions rejected.

## Update 2026-11-12, milestone 23: 1440 passed, 0 failed, 0 skipped
Full suite 1,440 passed in ~227s (+7 M23 controls over M22's 1,433). Tiers: recorded-run replay 850, host compiled code 406, static and unit 128, fresh emulator boot 56. New: `tests/test_m23_crosscheck.py` (7: oracle-misses-no-memory-form (0 CAPSTONE_MEM_ONLY), 605,099 reconciliation, VFP double-word stride=8, VFP single/word stride=4, candidate-literals-not-pointers, tracker legacy/current preservation, Thumb categorization). Film/effect source unchanged. Effect-level witness checker re-validated 5,000 NO_OVERLAP witnesses (5,000/5,000 accepted).

## Update 2026-11-12, milestone 24: 1446 passed, 0 failed, 0 skipped
Full suite 1,446 passed in ~224s (+6 M24 controls over M23's 1,440). Tiers: recorded-run replay 850, host compiled code 412, static and unit 128, fresh emulator boot 56. New: `tests/test_m24_dataflow.py` (6: ORACLE_ONLY-is-data-as-code, candidate-literals-no-pointer, no-unsound-shrink, metamorphic boundary flagging, negative constructed-candidate-base-store=OVERLAP, effect-split-stable). Film/effect source unchanged.

## Update 2026-11-16, milestone 25: 1516 passed, 0 failed, 0 skipped
Baseline first: 1,446 passed, 0 failed, 0 skipped (270.29 s; reports/pytest-m25-baseline.log). Final: 1,516 passed in 275.52 s, exit 0 (2026-11-16 19:42:53 → 19:47:31 −06:00; reports/pytest-m25-final.log). Tiers: recorded-run replay 850, host compiled code 482, static and unit 128, fresh emulator boot 56. New (+70): `tests/test_m25_analysis.py` (39: coprocessor field classes, PC-based block footprints, candidate-pointer negative/metamorphic controls incl. the taken-branch escape, boundaries and wrap, undecodable havoc, fail-closed unit hashing, M22 provenance restoration, effect_records CLI guard, census conservation, ORACLE_ONLY retention, scope extension, pointer-scope bounds, tracker invariants) and `tests/test_m25_recipe_editor.py` (31: editor vs real host-compiled card parser). No interruption, retry or failure. Film/effect/mod source unchanged; tier registration only in tests/conftest.py.

## Update 2026-11-16, milestone 26: 1606 passed, 0 failed, 0 skipped

**Baseline first:** 1,516 passed, 0 failed, 0 skipped (309.16 s; `reports/pytest-m26-baseline.log`).

**Final:** 1,606 passed in 254.02 s, exit 0, 2026-11-16 20:53:25 → 20:57:41 −06:00 (`reports/pytest-m26-final.log`, `reports/pytest-m26-final.times`). No interruption, retry or failure in the final run.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 870 |
| Host compiled code | 552 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+90):**

- `tests/test_m26_analysis.py` (70, host tier):
  - oracle v2;
  - transfer v1 defects and v2 fixes;
  - CFG v2;
  - conditional kill;
  - interprocedural pointer soundness: frame, store and byte-slot fixtures, plus a check that no proof was gained;
  - recount conservation and attribution;
  - watchlist;
  - pending-witness split;
  - DMA;
  - overwrite guard;
  - tracker invariants;
  - editor stock-rule warnings;
  - EXIF prototype.
- `tests/test_m26_recipe_recall.py` (20, replay tier): editor-written cards recalled through C1–C7 in 17 recorded emulator runs.

**Superseded runs:** intermediate targeted runs during development are kept in `reports/pytest-m26-*.log` and are not counted here.

**Sources changed:** film, effect and mod sources are unchanged. The recipe editor gained `stock_rule_warnings()`.

## Update 2026-11-18, milestone 27: 1655 passed, 0 failed, 0 skipped

**Baseline first:** 1,606 passed, exit 0, 276.78 s (`reports/pytest-m27-baseline.log`, `.times`).

**Final:** 1,655 passed, exit 0, 289.43 s, 2026-11-18 17:45:01 → 17:49:52 −06:00 (`reports/pytest-m27-final.log`, `.times`). Command: `python -m pytest tests -q -p no:cacheprovider`. No interruption, retry or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 875 |
| Host compiled code | 596 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+49):**

| File | Tier | Tests | Covers |
|---|---|---|---|
| `tests/test_m27_menu_abi.py` | host | 13 | static derivation vs upstream a private upstream change and the facts; mutation refusals; runtime cursor peeks |
| `tests/test_m27_witness_independent.py` | host | 31 | adversarial checker cases; oracle v3 layouts and the v2 defect; witness, block-direction and tracker records |
| `tests/test_m27_recipe_regression.py` | replay | 5 | fresh M27 boots equal M26 for C7, ISO/DR acceptance and two rollbacks |

**Superseded runs:** targeted runs during development (`reports/pytest-m27-*.log`) are not counted.

**Sources changed:** `src/x100t_dev/still_effects.py` gained the read-only `--peek` option, and `src/x100t_dev/menu_abi.py` is new. No film, effect or mod source changed.

## Update 2026-11-18, milestone 28: 1694 passed, 0 failed, 0 skipped

**Baseline first:** 1,655 passed, exit 0, 289.61 s (`reports/pytest-m28-baseline.log`, `.times`).

**Final:** 1,694 passed, exit 0, 280.87 s, 2026-11-18 18:38:10 → 18:42:54 −06:00 (`reports/pytest-m28-final.log`, `.times`). Command: `python -m pytest tests -q -p no:cacheprovider`. No interruption, retry, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 890 |
| Host compiled code | 620 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+39):**

| File | Tier | Tests | Covers |
|---|---|---|---|
| `tests/test_m28_gates.py` | host | 24 | callee-save rules (10 cases), bounded and unbounded switch, nested failure and recursion, the held-site table, svc as a call, the language-bank hazard, the MMIO census, the SD0 `mvn` read, the dial descriptor and table, the 0x5C3A41 overlap, metamorphic boundary shift, mutated literal, unresolved values, reader follow-up, tracker |
| `tests/test_m28_hide_films.py` | replay | 15 | hide-films specs, pickers, regression against `base1-c4` including JPEG patches, hidden-but-loaded, stock rows, hidden-film recipe, invalid entries, selected film kept, four recipe regressions against M26, dial Q-row steps |

**Superseded runs:** development runs (`reports/pytest-m28-gates.log`, `-hide-films.log`, `-new.log`) are not counted.

**Sources changed:** `mod/x100t_fx_recipes.c` (hide-films), `src/x100t_dev/still_effects.py` (`pickers`, `RELOAD`), `reports/m27_tools/witness_independent.py` (`svc` as a call). No film or effect code changed.

## Update 2026-11-19, milestone 29: 1727 passed, 0 failed, 0 skipped

**Baseline first:** 1,694 passed, exit 0. It took 976.12 s because emulator boots ran concurrently (`reports/pytest-m29-baseline.log`).

**Final:** 1,727 passed, exit 0, 288.83 s, 2026-11-18 22:53:13 → 22:58:03 −06:00 (`reports/pytest-m29-final.log`, `.times`). Command: `python -m pytest tests -q -p no:cacheprovider`. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 899 |
| Host compiled code | 644 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+33):**

| File | Tier | Tests | Covers |
|---|---|---|---|
| `tests/test_m29_gates.py` | host | 24 | regions and boundaries (8), table model (firmware rows and live image), patched text rows (6), enabled font row, retained census, interval switch, stock-only write watch and sentinel, preservation trace, dial half-cycle and symmetry, unresolved values by region |
| `tests/test_m29_hide_builtin.py` | replay | 9 | built-in hide-films and the tracker |

**Development failures** (fixed; the code under test was right):

- One expectation assumed that hiding every built-in film would leave the pickers unchanged. In fact the selected film keeps its row (FujiMod rule).

**Killed runs:** two background jobs (census, preservation trace) were killed externally (exit 4) while running in parallel with emulator boots. They were rerun sequentially and completed; the logs are in `reports/m29-prov/killed-attempt1/`.

**Native emulator crashes:** the native `function_watch` with all return sites crashed twice (exit 139); logs are in `reports/m29-prov/`. It was replaced by the instruction-point trace.

## Update 2026-11-19, milestone 30: 1768 passed, 0 failed, 0 skipped

**Baseline first:** 1,727 passed, exit 0, 296.24 s, run alone (`reports/pytest-m30-baseline.log`).

**Final:** 1,768 passed, exit 0, 287.48 s, 2026-11-18 23:38:24 → 23:43:14 −06:00 (`reports/pytest-m30-final.log`, `.times`). Command: `python -m pytest tests -q -p no:cacheprovider`. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 907 |
| Host compiled code | 677 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+41):**

| File | Tier | Tests | Covers |
|---|---|---|---|
| `tests/test_m30_gates.py` | host | 33 | NAND model records and table-loader bounds, font rows, effect classification (7), the 46-value table, boundary values (6), ABI negative control, held sites unchanged, recipe EXIF (4), page model (4), tracker, field-composed writers (3), MMIO classification |
| `tests/test_m30_features.py` | replay | 8 | page-written card, page hide/apply/JPEG, unhide, editor recipe EXIF on its recall shot, stock shot untouched, scenarios: no candidate writes, unsupported scenarios declared, MMIO writers recorded |

**Development failures** (fixed; recorded):

- recipe EXIF checked space before an existing description, giving a less precise refusal reason. It now checks for the description first.
- The NAND model silently dropped argument functions with no direct caller. They are now UNKNOWN rows.

## Update 2026-11-19, milestone 31: 1824 passed, 0 failed, 0 skipped

**Baseline first:** 1,768 passed, exit 0, 322.72 s (`reports/pytest-m31-baseline.log`). Additive edits to `still_effects.py` and `recipe_exif.py` were made while it ran (no emulator boot); disclosed in `X100T_M31_BASELINE.md`.

**Final:** 1,824 passed, exit 0, 279.02 s, 2026-11-19 00:36:23 → 00:41:04 −06:00 (`reports/pytest-m31-final.log`, `.times`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Superseded:** `reports/pytest-m31-prefinal.log` (1,822 passed, exit 0, 290.10 s, run alone) preceded the maximum-ISO edge run and its test; `reports/pytest-m31-gates.log` is a development run. Neither is counted.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 913 |
| Host compiled code | 727 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+56):**

| File | Tier | Tests | Covers |
|---|---|---|---|
| `tests/test_m31_gates.py` | host | 25 | flash ledger (count, rebuild, patched language ×3 and font rows, forced run-time destination, exact sites ×2), register audit, lz.rs dimensions, loader, MMIO negative control, DMA positive control, language reload, movie refusal, pointer and ABI negatives (3), recipe EXIF (3), page clear, harness guard, tracker |
| `tests/test_m31_features.py` | host | 25 | hide-films invalid IDs (8 + bool/float), settings with invalid IDs, card rows, last shown, invalid JSON, idempotent save; recipe-EXIF room, exact fill, 68-byte refusal, name shortening, refusals, preservation, tag order, safe writes |
| `tests/test_m31_scenarios.py` | replay | 6 | edge photos ×3 with no writes in the watched subranges, recipes applied, maximum ISO refused and rolled back, scenario status |

**Defects found by M31 tests:** the harness `state` shadowing (fixed before any counted run) and the hide-films float/bool IDs (fixed).

## Update 2026-11-19, milestone 32: 1867 passed, 0 failed, 0 skipped

**Baseline first, on a frozen workspace:** 1,824 passed, exit 0, 310.05 s; 1,698 input files hashed before and after with 0 differences (`reports/m32-prov/baseline/`).

**Final:** 1,867 passed, exit 0, 289.03 s, 2026-11-19 01:35:36 → 01:40:28 −06:00 (`reports/m32-prov/final/pytest.log`, `.times`; freeze compare in `freeze-compare.txt`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 926 |
| Host compiled code | 757 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+43):** `tests/test_m32_gates.py` (host, 19), `tests/test_m32_features.py` (host, 11), `tests/test_m32_scenarios.py` (replay, 13). See `X100T_M32_FEATURES_AND_TESTS.md`.

**Known defect recorded by a test:** `test_known_defect_hidden_current_film_has_no_picker_row` asserts the observed hide-films picker defect. It is not a failing test, and it must be updated when the mod is fixed.

## Update 2026-11-19, milestone 33: 1910 passed, 0 failed, 0 skipped

**Baseline first, on a frozen workspace:** 1,867 passed, exit 0, 340.04 s; 1,753 input files hashed before and after with 0 differences (`reports/m33-prov/baseline/`).

**Final:** 1,910 passed, exit 0, 295.24 s, 2026-11-19 17:50:38 → 17:55:38 −06:00 (`reports/m33-prov/final/`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 948 |
| Host compiled code | 778 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+43):** `tests/test_m33_features.py` (host) and `tests/test_m33_scenarios.py` (replay). See `X100T_M33_HANDOFF.md`. The mod source changed (hide-films picker fix); every boot and compiled-code test ran on the fixed mod.

## Update 2026-11-19, milestone 34: 1952 passed, 0 failed, 0 skipped

**Baseline first, on a frozen workspace:** 1,910 passed, exit 0, 297.99 s; 1,838 input files hashed before and after with 0 differences (`reports/m34-prov/baseline/`).

**Final:** 1,952 passed, exit 0, 295.79 s, 2026-11-19 18:27:30 → 18:32:29 −06:00 (`reports/m34-prov/final/`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 957 |
| Host compiled code | 811 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+42):** `tests/test_m34_gates.py` and `tests/test_m34_features.py` (host), `tests/test_m34_scenarios.py` (replay). See `X100T_M34_HANDOFF.md`.

## Update 2026-11-19, milestone 35: 1971 passed, 0 failed, 0 skipped

**Baseline first, on a frozen workspace:** 1,952 passed, exit 0, 303.48 s; 1,900 input files hashed before and after with 0 differences (`reports/m35-prov/baseline/`).

**Final:** 1,971 passed, exit 0, 298.95 s, 2026-11-19 19:05:18 → 19:10:18 −06:00 (`reports/m35-prov/final/`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 968 |
| Host compiled code | 819 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+19):** `tests/test_m35_gates.py` (host), `tests/test_m35_scenarios.py` (replay). See `X100T_M35_HANDOFF.md`.

## Update 2026-11-19, milestone 36: 1995 passed, 0 failed, 0 skipped

**Baseline first, on a frozen workspace:** 1,971 passed, exit 0, 300.75 s; 1,954 input files hashed before and after with 0 differences (`reports/m36-prov/baseline/`). Run in the foreground, nothing else running.

**Final:** 1,995 passed, exit 0, 295.11 s, 2026-11-19 19:59:45 → 20:04:43 −06:00 (`reports/m36-prov/final/`); 2,008 input files frozen with 0 differences. Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone. No interruption, skip or failure.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 980 |
| Host compiled code | 831 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+24):** `tests/test_m36_gates.py` (host, 12) and `tests/test_m36_scenarios.py` (replay, 12). See `X100T_M36_HANDOFF.md`. The mod source changed (edited-slot rows); every boot and compiled-code test ran on it.

## Milestone 37 (2026-11-21)

**Baseline first, on a frozen workspace:** 1,995 passed, exit 0, 340.98 s; 2,024 input files hashed before and after with 0 differences (`reports/m37-prov/baseline/`).

**Final:** 2,039 passed, exit 0, 309.90 s, 2026-11-21 01:54:17 → 01:59:30 −06:00 (`reports/m37-prov/final/`). Command: `python -m pytest tests -q -p no:cacheprovider`. Run alone in the foreground. No interruption, skip or failure. Freeze: 2,111 input files, 0 differences outside the run's own output directory; the raw comparison lists 3, all files the run wrote into `reports/m37-prov/final/` (both numbers are in `freeze-compare.txt`).

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 1,006 |
| Host compiled code | 849 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+44):** `tests/test_m37_gates.py` (host, 18) and `tests/test_m37_scenarios.py` (replay, 26). See `X100T_M37_HANDOFF.md`. No mod source changed; one read-only drive token (`SLOTS`) was added to `still_effects.py`.

## Milestone 38 (2026-11-21)

**Baseline first, on a frozen workspace:** 2,039 passed, 0 failed, 0 skipped, exit 0, 313.68 s (`reports/m38-prov/baseline/`). Freeze: 0 input mutations; 3 generated outputs in the run's own directory.

**Final:** 2,073 passed, 0 failed, 0 skipped, exit 0, 306.20 s, 2026-11-21 21:58:28 → 22:03:36 −06:00 (`reports/m38-prov/final/`). Command: `python -m pytest tests -q -p no:cacheprovider`, run alone in the foreground.

**Freeze:** 2,346 inputs before and after, **0 input mutations**. Raw: 2,346 → 2,349 files, 3 differences, all generated outputs the run wrote into `reports/m38-prov/final/` (`freeze-before.json`, `pytest.log`, `pytest.times`). `reports/m38_tools/freeze_compare.py` separates the two classes.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 1,032 |
| Host compiled code | 857 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+34):** `tests/test_m38_gates.py` (host, 8) and `tests/test_m38_scenarios.py` (replay, 26). The icon tests were written first and failed on the pre-fix runs (`reports/m38-prov/red/pytest.log`: 11 failed, 6 passed). The mod changed (`x100t_fx_slot_icon`); it was exercised by the `m38-*` emulator runs, not by the boot tier.

## Milestone 39 (2026-11-22)

**Baseline first, on a frozen workspace:** 2,073 passed, 0 failed, 0 skipped, exit 0, 320.15 s (`reports/m39-prov/baseline/`); 0 input mutations, 3 generated outputs.

**Final:** 2,137 passed, 0 failed, 0 skipped, exit 0, 307.93 s, 2026-11-21 23:23:36 → 23:28:46 −06:00 (`reports/m39-prov/final/`), run alone in the foreground. Freeze: 2,421 inputs, **0 input mutations**; raw 3 differences, all generated outputs in the run's own directory.

**Tiers:**

| Tier | Tests |
|---|---|
| Recorded-run replay | 1,056 |
| Host compiled code | 897 |
| Static and unit | 128 |
| Fresh emulator boot | 56 |

**New tests (+64):** `test_m39_gates.py` (host, 13), `test_m39_recipe_library.py` (host, 27; written first, red log in `reports/m39-prov/red/`), `test_m39_scenarios.py` (replay, 24). The suite runs with `env.sh` only (the workspace emulator), as in M37 and M38. A passing suite says nothing about a completed power-off.

## Milestone 40 (2026-11-28)

**Baseline:** 2,137 passed, 0 failed, 0 skipped (`reports/m40-prov/baseline/`); 0 input mutations.

**Final:** 2,203 passed, 0 failed, 0 skipped, exit 0, 368.06 s (`reports/m40-prov/final/`), run alone, **on the verified fork** (header recorded in `emulator-header.txt`). Freeze: 2,572 inputs, 0 input mutations; 4 generated outputs. Tiers: 1,067 replay, 952 host, 128 static, 56 boot.

**From M40 the regression runs on the fork:** the identity guard selects it in every process. Until M39 the suite loaded the workspace build.

## Milestone 41 (2026-11-28)

**Baseline:** 2,203 passed, 0 failed, 0 skipped (`reports/m41-prov/baseline/`); 0 input mutations of 2,590.

**Focused:** `tests/test_m41_fact_package.py`, 14 passed (`reports/m41-prov/focused.log`).

**Final:** 2,217 passed, 0 failed, 0 skipped, exit 0, 461.40 s (`reports/m41-prov/final/`), run alone on the verified fork. Freeze: 2,605 inputs, 0 input mutations; 2 generated outputs. Integrity: firmware, emulator `bd5b709e…`, both FujiMod trees and Jake's checkout verified (`integrity.json`).

**Log notice (recorded for the first time in M41, not new):** the pytest logs contain Python faulthandler reports "Windows fatal exception: access violation": 79 in the M40 final log, 79 in the M41 baseline and 78 in the M41 final. All are raised inside the emulator's preparation code (`tools/emulator/prepare/exr2.py` lines 779 `finish` and 853 `run`, and `harness_board.py` line 108 `_assemble`). The processes continue and every test passes, so these are exceptions the native module handles after faulthandler has printed them. They were not investigated in M41 and are not counted as failures. The single difference (78 versus 79) is one fewer report at `exr2.py:853`.

## Milestone 42 (2026-11-28)

**Baseline:** 2,217 passed, 0 failed, 0 skipped (`reports/m42-prov/baseline/`). 1 input mutation: my own `reports/m42_tools/av_history.py`, written while the run was in progress. 79 faulthandler notices.

**Focused:** `tests/test_m42_native_and_film.py`, 21 passed (`reports/m42-prov/focused.log`).

**Final:** 2,238 passed, 0 failed, 0 skipped, exit 0, 465.13 s (`reports/m42-prov/final/`), run alone on the verified fork (`bd5b709e…`) with `code_buffer_commit` active. Freeze: 2,694 inputs, 0 input mutations; 2 generated outputs. Integrity verified (`integrity.json`).

**Native exceptions, reported separately from pytest:**
- 78 faulthandler "access violation" notices, all at the three emulator construction and run sites;
- each is a handled Unicorn code-buffer commit (`X100T_M42_NATIVE_EXCEPTIONS.md`);
- the M42 fix acted 0 times in this run.

## Milestone 43 (2026-11-28)

**Baseline:** 2,238 passed, 0 failed, 0 skipped (`reports/m43-prov/baseline/`), 0 input mutations; 78 handled code-buffer commit notices; the fix acted 0 times.

**Focused:** `tests/test_m43_grain_and_sizes.py` and the updated `tests/test_m42_native_and_film.py` (gate parameter renamed).

**Final:** 2,266 passed, 0 failed, 0 skipped, exit 0, 494.00 s (`reports/m43-prov/final/`), run alone on the verified fork (`bd5b709e…`) with `code_buffer_commit` `1df1d8e8…`. Freeze: 2,805 inputs, 0 input mutations. Native exceptions, separately: 78 handled Unicorn code-buffer commits, 0 corrections acting, 0 unexpected, 0 fatal. Integrity verified (`integrity.json`).

## Milestone 44 (2026-11-28)

**Baseline:** 2,266 passed, 0 failed, 0 skipped (`reports/m44-prov/baseline/`). One input mutation: my own new `src/x100t_dev/test_chart.py`, written while the run was in progress. 79 handled code-buffer commits; the correction acted 0 times.

**Focused:** `tests/test_m44_effects.py` with the M42 and M43 tests, 72 passed (`reports/m44-prov/focused.log`).

**Final:** 2,289 passed, 0 failed, 0 skipped, exit 0, 471.61 s (`reports/m44-prov/final/`), run alone on the verified fork with `code_buffer_commit` `1df1d8e8…`. Freeze: 2,904 inputs, 0 input mutations. Native exceptions, separately: 79 handled Unicorn code-buffer commits, 0 correction activations, 0 unexpected, 0 fatal. Integrity verified (`integrity.json`).

## Milestone 45 (2026-11-28)

**Baseline:** 2,289 passed, 0 failed, 0 skipped (`reports/m45-prov/baseline/`), 0 input mutations; 79 handled commits; 0 correction activations.

**Focused:** `tests/test_m45_reliability.py` with the M42–M44 tests, 95 passed (`reports/m45-prov/focused.log`).

**Final:** 2,312 passed, 0 failed, 0 skipped, exit 0, 466.27 s (`reports/m45-prov/final/`), run alone on the verified fork with `code_buffer_commit` `1df1d8e8…`. Freeze: 3,001 inputs, 0 input mutations. Native exceptions, separately: 79 handled Unicorn code-buffer commits, 0 correction activations, 0 unexpected, 0 fatal. Integrity verified (`integrity.json`).

## Milestone 46 (2026-11-29)

**Baseline:** M45's final regression (2,312 passed, 0 failed, 0 skipped).

**Focused:** `tests/test_m46_menu_architecture.py` (35) with the M44, M45 and nested/native menu tests, 213 passed (`reports/m46-prov/focused.log`).

**Final:** 2,347 passed, 0 failed, 0 skipped, exit 0, 466.23 s, run alone (`reports/m46-prov/final/`); 0 input mutations of 3,507; native exceptions: 78 handled code-buffer commits, 0 correction activations, 0 unexpected, 0 fatal; integrity verified.

## Milestone 47 (2026-11-30)

**Baseline:** 2,347 passed, 0 failed, 0 skipped (`reports/m47-prov/baseline/`), 0 input mutations; 78 handled commits; 0 correction activations.

**Focused:** `tests/test_m47_effects.py` (41) and the updated parser, M38-gate and menu-catalog tests.

**First final attempt:** 2 failed (tests pinned to pre-M47 behavior), kept in `reports/m47-prov/final-attempt1/`.

**Final:** 2,392 passed, 0 failed, 0 skipped, exit 0, 510.36 s, run alone (`reports/m47-prov/final/`); 0 input mutations of 3,660; native exceptions: 79 handled code-buffer commits (M46's three innermost sites), 0 correction activations, 0 unexpected, 0 fatal; integrity verified.

## Milestone 48 (2026-11-30)

**Baseline:** 2,392 passed, 0 failed, 0 skipped (`reports/m48-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:**
- `tests/test_m48_clarity_host.py` (44, bit-identical to sealed M47);
- `tests/test_m48_settings.py` (43);
- M46/M47/M38/parser suites (409 passed together).

**Reset evidence:** `reports/m48_tools/reset_check.py`, 20/20 (`reports/m48-prov/reset.json`).

**Final:** 2,479 passed, 0 failed, 0 skipped (`reports/m48-prov/final/`); 0 input mutations of 3,746; 78 handled access-violation reports at M47's three known sites; 0 correction activations; integrity OK.

## Milestone 49 (2026-11-30)

**Baseline:** 2,479 passed, 0 failed, 0 skipped (`reports/m49-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m49_library.py` (56); M46–M48 suites.

**Library evidence:** `reports/m49_tools/library_check.py`, 33/33 (`reports/m49-prov/library.json`).

**Final:** 2,535 passed, 0 failed, 0 skipped; 0 input mutations of 3,832; 79 handled Unicorn reports at the three known sites (exr2.py:779, exr2.py:853, harness_board.py:108); 0 correction activations; integrity OK

## Milestone 50 (2026-12-01)

**Baseline:** 2,535 passed, 0 failed, 0 skipped (`reports/m50-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m50_recipes.py`; M38 pin (M50 hunks), M46-M49 and the host parser suites.

**Evidence:** `reports/m50_tools/check.py`, 57/57 (`reports/m50-prov/m50.json`).

**Final:** 2,607 passed, 0 failed, 0 skipped; 0 input mutations of 3,951; 79 handled Unicorn reports at the three known sites (exr2.py:779, exr2.py:853, harness_board.py:108); 0 correction activations; integrity OK

## Milestone 51 (2026-12-01)

**Baseline:** 2,607 passed, 0 failed, 0 skipped (`reports/m51-prov/attempts/baseline-attempt1/`); 79 handled reports; 0 activations. One input mutation, our own evidence file written mid-run.

**Focused:** `tests/test_m51_memory.py`; M38 pin, M48-M50 suites.

**Evidence:** `reports/m51_tools/check.py`, 33/33 (`reports/m51-prov/m51.json`).

**Final:** 2,653 passed, 0 failed, 0 skipped (`reports/m51-prov/final/`); 0 input mutations of 4,018; 79 handled Unicorn reports at the baseline sites (0 fatal); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 52 (2026-12-01)

**Baseline:** 2,653 passed, 0 failed, 0 skipped (`reports/m52-prov/baseline/`); 0 input mutations; 79 handled reports; 0 activations.

**Focused:** `tests/test_m52_films.py`; the M12 pin and ABI harness (M52 corrections), M38 pin, M51 memory.

**Evidence:** `reports/m52_tools/check.py`, 58/58 (`reports/m52-prov/m52.json`).

**Final:** 2,720 passed, 0 failed, 0 skipped (`reports/m52-prov/final/`); 0 input mutations of 4,161; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 53 (2026-12-01)

**Baseline:** 2,720 passed, 0 failed, 0 skipped (`reports/m53-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m53_recipes.py`; M37 pin (M53 hunks), M51 memory (M53 correction), M50 recipes, host parser.

**Evidence:** `reports/m53_tools/check.py`, 21/21 (`reports/m53-prov/m53.json`).

**Final:** 2,748 passed, 0 failed, 0 skipped (`reports/m53-prov/final/`); 0 input mutations of 4,290; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 54 (2026-12-02)

**Baseline:** 2,748 passed, 0 failed, 0 skipped (`reports/m54-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m54_leaks.py` (engine on the host with sanitizers, recorded evidence), M53, M51, M38 and parser suites.

**Evidence:** `reports/m54_tools/check.py`, 18/18 (`reports/m54-prov/m54.json`).

**Final:** 2,779 passed, 0 failed, 0 skipped (`reports/m54-prov/final/`); 0 input mutations of 4,368; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 55 (2026-12-02)

**Baseline:** 2,779 passed, 0 failed, 0 skipped (`reports/m55-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m55_leaks.py` (the parser with sanitizers, settings, menu, memory, evidence); M37 pin (M55 hunks), M51, M53 and M54 suites.

**Evidence:** `reports/m55_tools/check.py`, 33/33 (`reports/m55-prov/m55.json`).

**Final:** 2,845 passed, 0 failed, 0 skipped (`reports/m55-prov/final/`); 0 input mutations of 4,489; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 56 (2026-12-02)

**Baseline:** 2,845 passed, 0 failed, 0 skipped (`reports/m56-prov/baseline/`); 0 input mutations; 78 handled reports; 0 activations.

**Focused:** `tests/test_m56_borders.py` (engine at full size with sanitizers, parser, settings, menu, evidence); M37 pin (M56 hunks); eight corrected pins.

**Evidence:** `reports/m56_tools/check.py`, 41/41 (`reports/m56-prov/m56.json`).

**Final:** 2,939 passed, 0 failed, 0 skipped (`reports/m56-prov/final/`); 0 input mutations of 4,675; 78 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## Milestone 57 (2026-12-03)

**Baseline:** 2,939 passed, 0 failed, 0 skipped (`reports/m57-prov/baseline/`); 0 input mutations of 4,694; 79 handled reports; 0 activations.

**Focused:** `tests/test_m57_settings.py` (43 host state-machine tests: migration, damage, future formats, failed writes, power cuts), `tests/test_m57_stamp.py` (engine with sanitizers, recorded evidence, inventory, memory budget); M37 pin (M57 hunks); thirteen corrected pins.

**Evidence:** `reports/m57_tools/check.py`, 83/83 (`reports/m57-prov/m57.json`).

**Final:** 3,146 passed, 0 failed, 0 skipped (`reports/m57-prov/final/`); 0 input mutations of 4,898; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files). A first final run (1 stale format 2 pin) is kept in `reports/m57-prov/attempts/final-run1/`.
