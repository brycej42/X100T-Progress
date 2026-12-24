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

## Milestone 58 (2026-12-05)

**Baseline:** 3,146 passed, 0 failed, 0 skipped (`reports/m58-prov/baseline/`); 0 input mutations of 4,917; 78 handled reports; 0 activations.

**Focused:** `tests/test_m58_negative.py` (model, fixed point bit-exact with the reference, generated table, rebate, pass order and the once-per-capture window), `tests/test_m58_quality.py` (mode choice and key translation on the host, IMAGE QUALITY children, records and value rows, refusal when stock differs, entry and install); `tests/host/settings_host.c` gains the quality word.

**Evidence:** `reports/m58_tools/check.py`, 61/61 (`reports/m58-prov/check.json`). A first run (59/61: the single-pass check expected a record for a skipped repeat) is kept in `reports/m58-prov/attempts/batch3-check-two-passes/`. Measurements: `reports/m58-prov/quality.json`.

**Final:** 3,235 passed (89 more than M57's 3,146; 88 of them in M58's two test files), 0 failed, 0 skipped (`reports/m58-prov/final/`); 0 input mutations of 5,729; 79 handled Unicorn reports, all at the baseline sites (one more than this milestone's baseline: `test_fresh_boot_restores_the_stock_card` gave 11, as in M57's runs, against 10 at the M58 baseline); 0 correction activations; integrity OK; Taylor's 27 files unchanged; Jake's checkout status identical to the M57 seal. The M37 pin, M51 layout and M52 digest checks are among the passing tests.

## Milestone 59 (2026-12-05)

**Baseline:** 3,235 passed, 0 failed, 0 skipped (`reports/m59-prov/baseline/`); 0 input mutations of 5,749; 79 handled reports; 0 activations.

**Final:** 3,252 passed (17 more: `tests/test_m59_qualification.py`), 0 failed, 0 skipped (`reports/m59-prov/final/`); 0 input mutations of 5,834; 79 handled Unicorn reports, all at the baseline sites; 0 correction activations; integrity OK; Taylor's 27 files unchanged; Jake's checkout status identical to the M58 seal.

**Experimental emulator** (FujiMod `98e18fef`, opt-in, `X100T_M59_EMULATOR_QUALIFICATION.md`): its own qualification report only. The X100T board does not build there, so there are no stock passes. It is not equivalent to this regression.

**NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 60 (2026-12-05)

**Baseline:** 3,252 passed, 0 failed, 0 skipped (`reports/m60-prov/baseline/`); 0 input mutations of 5,858; 79 handled reports; 0 activations.

**Focused:** `tests/test_m60_card_budget.py` (7): the factory 81,920-sector budget, rebinding that keeps capacity, files and revision, refusal of undersized and out-of-bound budgets, writes past the card and past the budget refused with no change.

**Evidence:** RAW card runs `m60-r-*` and `m60-m-*` (`X100T_M60_RAW_CARD_PERSISTENCE.md`); experimental emulator stock runs in `m59-experimental/m60/qual/` (`X100T_M60_EMULATOR_REPAIR.md`), not equivalent to this regression.

**Final:** 3,259 passed (7 more: `tests/test_m60_card_budget.py`), 0 failed, 0 skipped (`reports/m60-prov/final/`); 0 input mutations of 5,901; 79 handled Unicorn reports, all at the baseline sites; 0 correction activations; integrity OK; Taylor's 27 files unchanged; Jake's checkout status identical to `records/m59-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 61 (2026-12-05)

**Baseline:** 3,259 passed, 0 failed, 0 skipped (`reports/m61-prov/baseline/`); 0 input mutations of 5,926; 79 handled reports; 0 activations.

**Focused:** no test changed or added. M61 changed no mod or `src/` file (58 files match `records/m60-end`).

**Evidence:** stock keyboard runs `m61-k-*` and calibration probes `m61-i-*` in the approved emulator (`X100T_M61_NATIVE_KEYBOARD.md`, `X100T_M61_INPUT_CALIBRATION.md`); the integration ledger `reports/m61-prov/integration_ledger.json`.

**Final:** 3,259 passed, 0 failed, 0 skipped in 751.29 s (`reports/m61-prov/final/`); 0 input mutations of 5,979 (the 4 differences are the run's own output files); 78 handled Unicorn reports, all at the baseline sites (one fewer than the baseline: `test_fresh_boot_restores_the_stock_card` gave 10 against 11, the variation already seen in M58); 0 correction activations; integrity OK; Taylor's 27 files unchanged; Jake's checkout (HEAD `<private rev>`) status identical to `records/m60-end` (its origin/main moved to `<private rev>` without a fetch by us).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 62 (2026-12-05)

**Baseline:** the M61 final regression (`reports/m61-prov/final/`, 3,259 passed, 0 mutations). No `mod/`, `src/` or test file changed since `records/m61-end`; the 58 source files match it.

**Focused:**
- No workspace test changed or added.
- Experimental P12 tests (outside this suite, `m59-experimental/m60`): `fujimod-emulator-controls` 9 passed, including the 3 new `x100t_calibration_tests`; `fujimod-catalog` 38 + 28 passed; `fujimod-catalog-remote` 4 passed.

**Evidence:**
- experimental build 4 stock runs `m62-*` (`reports/m62-prov/experimental/`);
- approved RAW CONVERSION runs `m62-r-*`;
- static keyboard and monochrome scans (`reports/m62-prov/`).

**Final:** `reports/m62-prov/final/`.
- 3,259 passed, 0 failed, 0 skipped in 760.55 s.
- 0 input mutations of 6,064. The 4 differences are the run's own output files.
- 78 handled Unicorn reports, all at the baseline sites. 0 correction activations.
- Integrity OK. Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m61-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 63 (2026-12-05)

**Baseline:** the M62 final regression (`reports/m62-prov/final/`, 3,259 passed, 0 mutations). No `mod/`, `src/` or test file changed since `records/m62-end`; the 58 source files match it.

**Focused:**
- No workspace test changed or added.
- Experimental loader tests (outside this suite): `experimental/m63_loader/test_loader.py`, 9 passed (`reports/m63-loader-tests.log`).

**Evidence:** experimental loader runs `m63-*` (`reports/m63-prov/experimental/`, `files.sha256`); the install plan `reports/m63-prov/plan-build7`; WB measurements `reports/m63-prov/wb-*.json`.

**Final:** `reports/m63-prov/final/`.
- 3,259 passed, 0 failed, 0 skipped in 738.85 s.
- 0 input mutations of 6,163. The 4 differences are the run's own output files.
- 79 handled Unicorn reports, all at the baseline sites (`test_fresh_boot_restores_the_stock_card` 11 against 10, the known variation). 0 correction activations.
- Integrity OK. Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m62-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 64 (2026-12-06)

**Baseline:** the M63 final regression (`reports/m63-prov/final/`, 3,259 passed, 0 mutations); `records/m63-end` verified (2,065 files) with the historical seals m19–m62 (`reports/m64-prov/historical-seals.txt`).

**Focused:**
- New: `tests/test_m64_mono_color.py` (56) and `tests/test_m64_recipe_update.py` (11). The suite grew by 70 since M63 (3,259 → 3,329); 67 of them are these two files.
- **M64 corrections, none weakened:**
  - `test_m38_gates` undoes 17 UPDATE RECIPE hunks before the MONOCHROMATIC COLOR ones and still reproduces the M37 file;
  - `test_m53_recipes` (first two rows unchanged, a third listed);
  - `test_m56_borders` (CREATIVE EFFECTS row 42);
  - `test_m57_settings` (48 slot entries, 0x400 an action);
  - with MONOCHROMATIC COLOR (exact new values, each with an M64 note): `test_m46_menu_architecture` (eight pages, values to 0x3ff), `test_m47_effects` (value names, limits, recipe size 50), `test_m48_settings` (limits), `test_m55_leaks` (recipe block 7 × 50), `test_m58_negative` (CREATIVE EFFECTS rows).
- Affected suites: 408 passed (`reports/m64-prov/` logs).
- Trial full run: 3,329 passed (1 h 52 min, machine contended; not the record).

**Emulator evidence (approved emulator, native input):**
- MONOCHROMATIC COLOR 95 of 95 (`reports/m64-prov/mono-check.txt`);
- WB SHIFT 65 of 65 (`wb-check.txt`);
- UPDATE RECIPE 14 of 14 (`update-check.txt`), the write-failure path an emulator boundary;
- framing: experimental emulator, `reports/m64-prov/experimental/` with `files.sha256`.

**Final:** `reports/m64-prov/final/`, run alone; no file was edited while it ran.
- 3,329 passed, 0 failed, 0 skipped in 782.51 s.
- 0 input mutations of 6,545. The 4 differences are the run's own output files.
- 79 handled Unicorn reports, the same sites and per-test counts as M63's. 0 correction activations.
- Integrity OK. Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m63-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 65 (2026-12-06)

**Baseline:** the M64 final regression (`reports/m64-prov/final/`, 3,329 passed, 0 mutations). `records/m64-end` was verified, along with the historical seals m19–m63 (`reports/m65-prov/historical-seals.txt`).

**Focused:**
- **New tests:** `tests/test_m65_raw_conversion.py` (11) and `tests/test_m65_native_menu.py` (9). The harness `tests/host/raw_host.c` compiles the mod's tag and key functions.
- **M65 corrections, none weakened:** each is an exact new value with a dated M65 note.
  - `test_m56_borders`: pages at STATE + 0x1500, 0x80.
  - `test_m57_settings`: the default branch of the slot table, 128 entries.
  - `test_m64_mono_color`: 8 of 16 page slots used; the toned-film predicate in `x100t_fx_settings.h`.
  - `test_m64_recipe_update`: span 128, `cmp r12, #128`.
  - `tests/host/settings_host.c`: the two new state arrays.
- M46–M65 files: 1,033 passed (`reports/m65-prov/focus-final.log`).
- **Outside this suite:**
  - experimental loader tests: 9 passed (`reports/m65-prov/loader-tests.log`);
  - M62 Rust calibration tests in `m59-experimental/m60/src`: 9 passed, including the 3 `x100t_calibration_tests` (`rust-calibration-tests.log`).

**Emulator evidence:**
- **Approved emulator, native input:**
  - MONOCHROMATIC COLOR availability: 33 of 33 (`checks/avail.json`, final build; pass 1 the same);
  - capacity build: 17 of 17 (`checks/diag.json`). The cold-boot photo check was corrected to the kept card's earlier shot plus exactly one new shot.
- **Experimental emulator, opt-in:**
  - RAW CONVERSION: 21 of 21 (`checks/raw-matrix.json`);
  - UPDATE RECIPE faults: 11 of 11 (`checks/update-faults.json`);
  - framing watches: `reports/m65-prov/experimental/`.

**Final:** `reports/m65-prov/final/`, run alone; no file was edited while it ran.
- 3,349 passed, 0 failed, 0 skipped in 819.93 s.
- 0 input mutations of 8,854. The 4 differences are the run's own output files.
- 79 handled Unicorn reports, at the same sites and with the same per-test counts as M64's. 0 correction activations.
- Integrity OK. Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m64-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 66 (2026-12-06)

**Baseline:** the M65 final regression (`reports/m65-prov/final/`, 3,349 passed, 0 mutations). `records/m65-end` verified: 4,545 entries, 0 mismatches. 363 historical record files unchanged (`reports/m66-prov/baseline.txt`).

**Focused:**
- **New tests:** `tests/test_m66_raw_conversion.py` (11) and `tests/test_m66_setting_control.py` (8). Host harnesses: `settings_host.c` gains the `policy` op (built only with `FX_HOST_POLICIES`); `raw_host.c` gains `valid`.
- **M66 corrections, none weakened:** each is an exact new value with a dated M66 note.
  - `test_m65_native_menu`, `test_m65_raw_conversion`, `test_m64_mono_color`, `test_m64_recipe_update`, `test_m57_settings`, `test_m56_borders`, `test_m46_menu_architecture`: the SETTING CONTROL page and settings, and the card films on the conversion picker.
  - `test_custom_settings`: `policies` takes 4 of the 60 reserved bytes.
  - `test_m33_features`: base-row hiding with `CARD_TABLE_KEYS_NOT_FILMS`.
  - `test_m38_gates`: 13 M66 hunks generated from M65's sealed `x100t_fx_recipes.c` (`reports/m66_tools/hunks.py`). The M37 pin still reproduces exactly.
  - `test_m58_negative`: CREATIVE EFFECTS + SETTING CONTROL.
- M66 and affected files: 357 passed (`reports/m66-prov/focus-5.log`).
- **Outside this suite:**
  - loader tests: 9 passed (`loader-tests.log`);
  - Rust control tests in `m59-experimental/m60/src`: 9 passed (`rust-tests.log`).

**Emulator evidence:**
- **Approved emulator, native input:** SETTING CONTROL 9 of 9 (`checks/control-a.json`).
- **Experimental emulator, final plan** (`reports/m66-prov/experimental/`):
  - card films in RAW CONVERSION 7 of 7 (`checks/card-raw-final.json`);
  - conversion effects 4 of 4 (`checks/conv-effects-final.json`);
  - WB SHIFT in RAW CONVERSION 24 of 24 (`checks/wb-shift-final.json`).
- The earlier-plan checks are kept beside them. WB SHIFT with back-to-back presses gave 23 of 24: a held DOWN repeated once on the grid.

**Final:** `reports/m66-prov/final/`, run alone; no file was edited while it ran.
- 3,369 passed, 0 failed, 0 skipped in 810.01 s.
- 0 input mutations of 16,028. The 4 differences are the run's own output files.
- 79 handled Unicorn reports, at the same sites and with the same per-test counts as M65's. 0 correction activations.
- Integrity OK. Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m65-end`.
- **First final run, kept as `final-pass1`:** 4 failed (the four source checks corrected above), 3,365 passed, 0 mutations. The whole suite was then rerun.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 67 (2026-12-07)

**Baseline:** the M66 final regression (`reports/m66-prov/final/`, 3,369 passed, 0 mutations). `records/m66-end` verified (`reports/m67-prov/baseline.txt`).

**Focused:**
- **New tests:** `tests/test_m67_active_recipe.py` (6). Host harness: `tests/host/parser_host.c` defines `x100t_fx_select[128]`. The first focused run, without it, gave 366 link errors (`reports/m67-prov/focused-1.txt`).
- **M67 corrections, none weakened:** each is an exact new value with a dated M67 note.
  - `test_m66_setting_control`, `test_m57_settings`, `test_m64_recipe_update` (two tests), `test_m65_native_menu`: the slot table's `A, A` at 0x40a/0x40b, the action enum and `MANAGE_ROWS`.
  - `test_m38_gates`: 12 M67 hunks generated from M66's sealed `x100t_fx_recipes.c` (`reports/m67_tools/hunks.py`). The M37 pin still reproduces exactly.
- M67 and affected files, with the 9 loader tests: 1,372 passed (`reports/m67-prov/focused-2.txt`).

**Emulator evidence:**
- **Approved emulator, native input:** active recipe, UNSELECT and COMPARE WITH CURRENT, 12 of 12 (`checks/recipe-runs.json`).
- **Experimental emulator:**
  - geometry, 9 sizes and control: every conversion 4896 × 3264, one pass, none skipped (`checks/geometry.txt`);
  - effect matrix, 5 of 13 pass. The other 8 are partial, each with its recorded cause (`checks/conv-matrix.json`);
  - card film identity, 6 of 6 as stated (`checks/card-identity.json`);
  - the M67 plan: OFF and GRAIN shot and conversion byte-identical to the M66 plan's (`qual67m/m67-p-*`).
- **Failed attempts, kept under their own names:**
  - `m67-g-size1..8` (supply-off at R:400);
  - `m67-c-*-pass1` and `-pass2` (lost keys, then supply-off with no save);
  - `m67-s-off-pass1` (stopped mid-run);
  - `m67-d-explicit-pass1` (wrong picker row).

**Final:** `reports/m67-prov/final/`, run alone; no file was edited while it ran.
- 3,375 passed, 0 failed, 0 skipped in 777.82 s.
- 0 input mutations of 19,191. The 4 differences are the run's own output files.
- Handled Unicorn reports (expected, recorded separately): 78, at the same three sites as M66's 79. There is one fewer in `test_card_and_sweep::test_fresh_boot_restores_the_stock_card` (10, against 11). 0 correction activations, 0 unexpected or fatal faults.
- Integrity OK (firmware, approved emulator, FujiMod trees, Jake's checkout). Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m66-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**


## Milestone 68 (2026-12-07)

**Baseline:** the M67 final regression (`reports/m67-prov/final/`, 3,375 passed, 0 mutations). `records/m67-end` verified: 5,427 files, 0 mismatches (`reports/m68-prov/baseline.txt`).

**Focused:** the effect, settings, menu, RAW conversion, lease, film-processing and gate tests (18 files): 525 passed (`reports/m68-prov/focused-1.txt`). No test was added or corrected. M68 changed only runner steps and a diagnostic-only `#ifdef` block; the default mod image is byte-identical to M67's.

**Emulator evidence (experimental, build 4):**
- completion traces `qual68/m68-t-*`: the M67 power-offs were a lost STORE key, then stock AUTO POWER OFF (`checks/completion-trace.json`);
- conversion matrix `qual68c`: 36 of 36 runs wrote their converted JPEG, with one pass each and the RAF unchanged (`checks/conv-runs.json`, `shot-vs-conv.json`, `scene.json`);
- lease survey `qual68l` (diagnostic plan): the conversion's record group has one slot, and it is reserved;
- exposure and stock controls `qual68e`: 23 exposure runs, 10 control runs, the menu walk and the tone watch (`checks/exposure.json`).
- **Failed attempts, kept under their own names:**
  - `m68-c-expired-pilot1` and `m68-r-off-pilot1`: the trace outlasted AUTO POWER OFF;
  - `m68-r-acros-pick1` and `m68-r-mono-pick1`: wrong picker row;
  - `qual68e/failed-env/`: an approved `env.sh` in the shell.

**Final:** `reports/m68-prov/final/`, run alone; no file was edited while it ran.
- 3,375 passed, 0 failed, 0 skipped in 791.22 s.
- 0 input mutations of 22,929. The 4 differences are the run's own output files.
- Handled Unicorn reports (expected, recorded separately): 78, at the same sites and with the same per-test counts as M67's. 0 correction activations, 0 unexpected or fatal faults ("Fatal Python error" 0).
- Integrity OK (firmware, approved emulator, FujiMod trees, Jake's checkout). Taylor's 27 files unchanged.
- Jake's checkout (HEAD `<private rev>`): status identical to `records/m67-end`.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Milestone 69 (2026-12-07)

**Baseline:** the M68 final regression (`reports/m68-prov/final/`, 3,375 passed, 0 mutations). `records/m68-end` verified against the M68 tree: 5,941 OK (`reports/m69-prov/m68-live-verify.txt`). Seal drift of m19-end to m66-end explained in `X100T_M69_HISTORICAL_INTEGRITY.md`.

**Focused:** `tests/test_m69_seal_snapshot.py` (5 new tests, disposable fixtures) and `tests/test_m6[5-8]_*.py`: 50 passed (`reports/m69-prov/focused-1.txt`). No existing test was changed.

**Emulator evidence (experimental, build 4; copied to `reports/m69-prov/experimental/`):**
- wireless `qual69w`: module initialization from WIRELESS COMMUNICATION and PC AUTO SAVE SETTING, with and without the M67 plan; the network-list scan;
- still scene `qual69s`: `--sensor-scene` chart and gray runs, program AE, mod-loaded, shutter 1/125–1/2000 (`still-scene.json`);
- controls `qual69e`: Fn1, Q, EDIT/SAVE QUICK MENU, SET-UP 2, eye-sensor GPIO input in every VIEW MODE state.
- **Failed attempts, kept:** `m69-w-comm2-wrongkind`, `m69-w-comm2-nullstate`, `m69-w-manual` (AUTO POWER OFF), seven `m69-s-*-crlf`, `m69-s-law-500/1000`, `m69-e-buttons-fn6`.

**Final:** `reports/m69-prov/final/`, run alone; no file was edited while it ran.
- 3,380 passed, 0 failed, 0 skipped in 794.08 s.
- Freeze: 23,683 inputs before and after, 0 input mutations; the 4 differences are the run's own outputs.
- Integrity: firmware, emulator, trees and Jake's checkout OK; Jake's status identical to `records/m68-end`; adapted engines 27 of 27 unchanged.
- Handled faults: 79 (M68: 78); the extra one is in `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card` (10 → 11), a handled report in a passing test. Correction activation lines in the log: 0 (captured output of passing tests is hidden).

## Milestone 70 (2026-12-07)

**Baseline:** the M69 final regression (`reports/m69-prov/final/`, 3,380 passed, 0 mutations). `records/m69-end` verified from its own archive: 2,980 of 2,980 (`reports/m70-prov/baseline.txt`).

**Focused:** `tests/test_m69_seal_snapshot.py` and `tests/test_m6[5-8]_*.py`: 50 passed (`reports/m70-prov/focused-1.txt`). Every `reports/m70_tools` module and the runner compile. No test was added or changed.

**Emulator evidence (experimental, build 4; copied to `reports/m70-prov/experimental/`, large files listed in `left-off-large.sha256`):**
- 73 runs, all returning 0:
  - tone `qual70a` and `qual70c`;
  - noise reduction `qual70b`;
  - films `qual70f`;
  - still-engine words `qual70i` and `qual70j`;
  - shutter `qual70s`;
  - DRAM trace `qual70x`.
- Measurements are in `reports/m70-prov/measure/`.
- Determinism: a repeated stock shot is byte-identical.
- **Failed or inconclusive, kept:**
  - the full-DRAM dump diff (`qual70x`, 1,352 / 2,431 candidate words, menu and heap churn; superseded by the still-engine read);
  - the ISO 3200 NR runs at 1/125 (overexposed);
  - the 1/500 HIGHLIGHT runs (white below the highlight segment, no effect);
  - the first `measure.py` PEEK parser (wrong report field);
  - `reports/m70_tools/dis.py` (shadowed the stdlib `dis`; renamed `armdis.py`).

**Final:** `reports/m70-prov/final/`, run alone; no file was edited while it ran.
- 3,380 passed, 0 failed, 0 skipped in 797.79 s.
- Freeze: 29,068 inputs before and after, 0 input mutations; the 4 differences are the run's own outputs.
- Integrity: firmware, emulator, trees and Jake's checkout OK; Jake's status identical to `records/m69-end`; adapted engines 27 of 27 unchanged.
- Handled faults: 79, per test and per innermost frame identical to M69 (1 distinct thread). Correction activation lines in the log: 0 (captured output of passing tests is hidden).

## Milestone 71 (2026-12-08)

**Baseline:** the M70 final regression (`reports/m70-prov/final/`, 3,380 passed, 0 mutations). `records/m70-end` verified from its own archive (`reports/m71-prov/baseline.txt`).

**Focused:** `tests/test_m71_seal_inputs.py` (3, new), `tests/test_m71_gain_grid.py` (5, new), `tests/test_m69_seal_snapshot.py` and `tests/test_m6[5-8]_*.py`: 58 passed (`reports/m71-prov/focused-1.txt`). Every `reports/m71_tools` module and the runner compile.

**Emulator evidence (experimental, build 4; copied to `reports/m71-prov/experimental/`, 11 large files listed in `left-off-large.sha256`):**
- `qual71w` bus transaction watches: shot base, shot HL +2, change HL +2. All returned 0.
- `qual71p` shadow write watches: HL +2, NR +2. All returned 0.
- `qual71t` grid read watches: HL +1 (PROVIA), Velvia HL +1, ACROS SH −1. All returned 0; each memory watch reached its 65,536-record bound on another table (recorded).
- Determinism: the HL +2 shot in `qual71w` and in `qual71p` gave byte-identical JPEGs (8efb7195…).
- **Failed or not run, kept:**
  - `m71-w-shot-base-envconflict` (env.sh sourced before the experimental runner);
  - `m71-w-chg-nr+2`, `m71-w-shot-nr+2`, `m71-w-shot-sh-2` prepared, not run.

**Final:** `reports/m71-prov/final/`, run alone; no file was edited while it ran.
- 3,388 passed, 0 failed, 0 skipped in 790.11 s.
- Freeze: 32,380 inputs before and after, 0 input mutations; the 5 differences are the run's own outputs.
- Integrity: firmware, emulator, trees and Jake's checkout OK; Jake's status identical to `records/m70-end`; adapted engines 27 of 27 unchanged.
- Handled faults: 79, per test identical to M70 (1 distinct thread). Correction activation lines in the log: 0.

## Milestone 72 (2026-12-08)

**Baseline:** the M71 final regression (`reports/m71-prov/final/`, 3,388 passed, 0 mutations). `records/m71-end`, `m70-end` and `m69-end` verified from their own archives (`reports/m72-prov/baseline.txt`).

**Focused:** `tests/test_m72_half_step_tone.py` (new; 21 functions, 56 cases): 81 combinations for each tone-indexed key range, every variant, the independent definition, and negative controls (unsupported half values, keys >= 225, keys not at the anchor, RAW development suspension). Changed expectations in `test_m25`, `m38`, `m47`, `m48`, `m55`, `m56`, `m57`, `m58`, `m64` and `test_parser_host` are each marked "M72 (2026-12-08)" with their reason (recipe layout 50 → 52 bytes, values 20 / 21, tone numbers in recipes, the recipes state block 0x170); pre-change copies are in `reports/m72-prov/pre-change/`. Dated corrections within the new file: the second key block and keys 200–224 (2026-12-08). Broader subset before the final: 3,451 passed (`reports/m72-prov/dev/subset.log`).

**Emulator evidence (experimental, build 4; `m59-experimental/m60/qual72`; copied to `reports/m72-prov/experimental/`, 264 large files listed in `left-off-large.sha256`):**
- Plans a–d (X100T_M72_HALF_STEP_TONE.md). Batches 1–9; measurements in `reports/m72-prov/measure/`.
- Integer levels: stock vs mod pixels, max difference 0. Half levels: 0 of 168 wedge checks outside their neighbors (plan-b and plan-d). RAW CFA unchanged. Conversion at the recorded integer (plan-b and plan-d).
- The three prepared M71 watches ran (rc 0, 0 omitted).
- **Failed attempts, kept:** batch 1 nav1 (19 runs); plan-b peek address; plan-b Velvia +1.5 captured at +1; plan-c keys 200–224 at the anchor (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).

**Final:** `reports/m72-prov/final/`, run alone; no file was edited while it ran.
- 3,451 passed, 0 failed, 0 skipped in 855.79 s. The 3,388 M71 tests are kept; 63 cases are new.
- Freeze: 42,352 inputs before and after, 0 input mutations; the 5 differences are the run's own outputs.
- Integrity: firmware, emulator, trees and Jake's checkout OK; Jake's status identical to `records/m71-end`; adapted engines 27 of 27 unchanged.
- Handled faults: 79, per test and per innermost frame identical to M71 (1 distinct thread). Correction activation lines in the log: 0.

## Milestone 73 (2026-12-08)

**Baseline:** the M72 final regression (`reports/m72-prov/final/`, 3,451 passed, 0 mutations). `records/m72-end`, `m71-end`, `m70-end` and `m69-end` verified (`reports/m73-prov/baseline.txt`).

**Focused:** `tests/test_m73_tone_keys_and_recipe_cursor.py` (new; 7 tests): the firmware's tone-key tables against plan-d's decode for 75 codes × 6 variants (runtime adjustment data `reports/m73-prov/cfg-42068000.bin`), mode rows, and the recipe cursor (value only for RECIPES, no writer, read entry unchanged). Dated corrections, each marked "M73 correction (2026-12-08)" with pre-change copies in `reports/m73-prov/pre-change/`: `test_m49_library.py` (`x100t_translate_entry` now asks `x100t_fx_action_value`) and `test_m38_gates.py` (the M73 recipe hunk registered in the source-history rewind).

**Emulator evidence (experimental, build 4; `m59-experimental/m60/qual73`; copied to `reports/m73-prov/experimental/`, 238 large files listed in `left-off-large.sha256`):**
- 137 distinct measured tone runs: 135 gain tables equal the definition; the other 2 are recorded harness-defect runs. Measurements in `reports/m73-prov/measure/`.
- DR (30), ISO (16), films (63, all 20 built-in), RAW+JPEG (7, CFA identical), Q with the command dial (11), recipes and settings, recipe cursor (plan-e failed, plan-f 6 runs), plan-f identity (4 pairs byte-identical), NR words (10 watches, 0 omitted), CL burst (15 frames).
- **Failed attempts, kept:** plan-e recipe cursor; recipe navigation into SET-UP; monochrome HIGHLIGHT runs that set SHADOW (measured as SHADOW); wrapped three-row recipe list; pilot-name reruns (X100T_M73_TONE_QUALIFICATION.md, X100T_M73_RECIPE_IMPROVEMENTS.md).

**Final pass 1:** `reports/m73-prov/final-pass1/`, run alone: 3,457 passed, **1 failed** (`test_m38_gates.py::test_m37_mod_unchanged_except_the_fix`: the source-history rewind did not know the M73 recipe hunk), 0 input mutations. Kept; the test was corrected as above.

**Final:** `reports/m73-prov/final/`, run alone; no file was edited while it ran.
- 3,458 passed, 0 failed, 0 skipped in 863.68 s. The 3,451 M72 tests are kept; 7 are new.
- Freeze: 56,275 inputs before and after, 0 input mutations; the 5 differences are the run's own outputs.
- Integrity: firmware, emulator, trees and Jake's checkout OK; Jake's status identical to `records/m72-end`; adapted engines 27 of 27 unchanged.
- Handled faults: 78 (M72: 79), 1 distinct thread. Per test identical to M72 except `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`, 10 reports instead of 11 (innermost `exr2.py:853 run`); pass 1 also had 78. The cause was not investigated; the test passes. Correction activation lines in the log: 0. Unexpected or fatal faults: 0.

## Milestone 74 (2026-12-10)

**Baseline:** the M73 final regression (`reports/m73-prov/final/`, 3,458 passed, 0 mutations). `records/m73-end`, `m72-end`, `m71-end`, `m70-end` and `m69-end` verified (`reports/m74-prov/baseline.txt`).

**Focused (new, 8 tests):**
* `tests/test_m74_raf_dissect.py`: synthetic RAF.
* `tests/test_m74_persistence_and_brackets.py`:
  * power-cycle twins at max 0;
  * the C2 sequence and the kept failed attempts;
  * the unchanged anchor rule;
  * every bracket frame equal to its film's single shot, with 15 FilmModes;
  * distinct bracket frames;
  * the burst-effect matrix and the continuous-skip rule;
  * the runner corrections and the opt-in face results.
* Loader tests (`experimental/m63_loader`): 9 passed after the runner change.

**Emulator evidence** (experimental, build 4; `m59-experimental/m60/qual74`): copied to `reports/m74-prov/experimental/`, 6,235 files; 235 large files are listed in `left-off-large.sha256`.
* **RAW:** plan-c, plan-d and stock RAFs are byte-identical in manual focus. The M73 difference was AF-S focus timing.
* **Persistence:** 3 cycled/uncycled pairs at max 0, plus restore-then-step, never-saved C7 and C2 save/recall across a cycle.
* **DRIVE:** single, CL and CH, 16–17 frames per held press, rate about 3 fps in both modes.
* **FILM SIMULATION BKT:** 9 runs, 27 frames, all 20 picker films, each frame max 0 to its single shot. Brackets complete only with `--face-results empty`.
* **Burst effects:** tone in CL, CH and BKT; Color Chrome absent in CL and present in BKT.
* **Failed attempts, kept:**
  * flat-field and undialed persistence pilots (runner defects, corrected);
  * brackets without face results (0 frames);
  * three C2 saves without BACK;
  * the ACROS reference that set SHARPNESS.

* **Final:** `reports/m74-prov/final/`, run alone with M73's invocation (`python -m pytest tests -q -p no:cacheprovider`). No file was edited while it ran.
  * 3,466 passed, 0 failed, 0 skipped in 841.99 s. The 3,458 M73 tests are kept, and 8 are new.
  * Freeze: 66,543 inputs before and after, 0 input mutations.
  * Integrity: firmware, emulator, trees and Jake's checkout are OK. Jake's status is identical to `records/m73-end`, and the adapted engines are 27 of 27 unchanged.
  * Handled faults: 79 (M73: 78), in 1 distinct thread. Per test they are identical to M73 except `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`, which has 11 reports instead of 10 (innermost `exr2.py:853 run`). It is the same test that differed between M72 (11) and M73 (10); the cause was not investigated, and the test passes.
  * Correction activation lines: 0. Unexpected or fatal faults: 0.
* **First final run, kept:** `reports/m74-prov/final-nofh/`.
  * Run with `-p no:faulthandler`: 3,466 passed in 854.51 s, 0 input mutations of 66,528.
  * It records no handled faults because faulthandler was off, so it was rerun with M73's invocation above to make the fault counts comparable.

## Milestone 79 (2026-12-15)

* **Final regression, run alone:** `reports/m79-prov/final/`, faulthandler on.
  * 3,552 passed, 0 failed, 0 skipped, in 863.68 s.
  * 79 handled faults, identical to M78 by test and frame.
  * 0 input mutations of 110,023; 0 unexpected changes.
* **New tests:** `tests/test_m79_vignette_native.py` (15 cases).
* **Corrected pins:** fifteen test files carry an "M79 correction" (X100T_M79_REGRESSION.md, X100T_M79_NATIVE_VIGNETTE.md §4).
* **Stopped first run:** kept at `m59-experimental/m79/final-stopped-1` (X100T_M79_REGRESSION.md §2).

## Milestone 80 (2026-12-15)

* **Final regression, run alone:** `reports/m80-prov/final/`, with faulthandler on.
  * 3,575 passed, 0 failed, 0 skipped, in 884.15 s.
  * 79 handled faults, identical to M79's by test and frame.
  * 0 input mutations of 113,470; 0 unexpected changes.
* **New tests:** `tests/test_m80_playback.py` (23 cases: the playback mod compiled for a 32-bit host against the stock table read from x100t-111). Outside `tests/`: `experimental/m80_supervisor/test_supervise.py` (12 cases).
* **Corrected pins:** two blocker-database pins carry an "M80 correction" (`tests/test_m78_standing.py`, `tests/test_m77_naming_and_builds.py`; X100T_M80_REGRESSION.md section 2).
* **Count:** 3,552 + 23 = 3,575, with 0 removed (X100T_M80_TEST_INVENTORY.md).

## Milestone 81 (2026-12-16)

* **Final regression, run alone:** `reports/m81-prov/final/`, with faulthandler on.
  * 3,610 passed, 0 failed, 0 skipped, in 977.04 s.
  * 78 handled faults (M80: 79); the difference is the known 10/11 variation of `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`.
  * 0 input mutations of 116,968; 0 unexpected changes.
* **New tests:**
  * `tests/test_m81_playback.py` (12 cases: the encoder table, the index of every added size, near misses, the hook words);
  * `tests/test_m81_raf_geometry.py` (20: the RAF transform on a 32-bit host, every guard, the install word);
  * `tests/test_m81_dev_switches.py` (3: the SMOOTH SKIN engine bytes, default-build exclusion, the runner's power check).
* **Corrected pins** ("M81 correction"):
  * `tests/test_m80_playback.py` (2496×920);
  * `tests/test_m78_standing.py` and `tests/test_m77_naming_and_builds.py` (B-24, B-25);
  * `tests/test_m78_vignette.py` (M81's define-gated calls removed before the order check);
  * `experimental/m63_loader/test_loader.py` (unknown build '11').
* **Count:** 3,575 + 35 = 3,610, with 0 removed.

## Milestone 82 (2026-12-16)

* **Final regression, run alone:** `reports/m82-prov/final/`, with faulthandler on.
  * 3,626 passed, 0 failed, 0 skipped, in 894.88 s.
  * 79 handled faults (M81: 78); the difference is the known 10/11 variation of `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`.
  * 0 input mutations of 120,842; 0 unexpected changes.
* **New tests:**
  * `tests/test_m82_interworking.py` (5: `ArmSymbols` refusal, the Thumb file set, the ARM entry marks, the typed trampoline, a link test of `bl`/`blx` by symbol type);
  * `tests/test_m82_smooth_skin.py` (6: value 23 in format 3, setting ids, the CREATIVE EFFECTS row, FujiMod's recipe key, the pass's setting read and conversion refusal, the engine linked by default);
  * `tests/test_m82_evidence.py` (4: stock RAW, setter audit, hook words against the firmware, stack bounds).
* **One more parametrized case:** `tests/test_m57_settings.py::test_value_out_of_range_refuses_the_record[23]` (FX_LIMITS has 24 entries).
* **Corrected pins** ("M82 correction"), for the native SMOOTH SKIN value and the M82 blocker database: test_m38_gates, test_m47_effects, test_m48_settings, test_m55_leaks, test_m56_borders, test_m57_settings, test_m58_negative, test_m64_mono_color, test_m64_recipe_update, test_m65, test_m66, test_m78_vignette, test_m79_vignette_native, test_m81_dev_switches, test_m78_standing, test_m77_naming_and_builds (X100T_M82_REGRESSION.md).
* **Outside `tests/`:** `experimental/m63_loader/test_loader.py` and `experimental/m80_supervisor/test_supervise.py`, 22 passed (`reports/m82-prov/loader-qual.log`).
* **Count:** 3,610 + 15 + 1 = 3,626, with 0 removed.

## Milestone 83 (2026-12-17/18)

* **Final regression, run alone:** `reports/m83-prov/final/`, with faulthandler on and the M83 write guard.
  * 3,687 passed, 0 failed, 0 skipped, in 948.15 s; pytest exit 0.
  * 78 handled faults (M82: 79), in the same tests and innermost frames; the known stock boot test had 10 of its usual 10–11 (`faults.txt`).
  * Freeze: 125,788 immutable inputs, 0 mutations, 0 unexpected. The 32 differences are 23 generated test outputs, 5 temporary working files, 1 generated test fixture and 3 files of the run's own output (`freeze-categories.txt`).
* **New tests:**
  * `tests/test_m83_evidence.py` (15: kernel status words and their native reads, the NR field, the drive root and
    counter, the build matrix and mem* review, SMOOTH SKIN portraits, inventory/ledger/blockers, RESIZE outputs and
    M81's set rerun, stock S RAW, the mixed cards, PROTECT, malformed files, Thumb-image stores);
  * `tests/test_m83_partial_recipes.py` (17: FujiMod's tone_effects lists, malformed lists,
    absent/OFF/zero/default values, VIGNETTE with SMOOTH SKIN, invalid values);
  * `tests/test_m83_write_guard.py` (29: protected and allowed paths, every write path refused, junctions and
    symlinks, a reused historical helper, output directories, snapshot content against metadata, the shim in child
    processes).
* **Corrected pins** ("M83 correction"): test_m38_gates (the B-26 recipe hunks), test_m79_vignette_native (FujiMod's
  tone_effects list) and test_m77_naming_and_builds (the M83 blocker database) (X100T_M83_REGRESSION.md).
* **Outside `tests/`:** `experimental/m63_loader/test_loader.py` and `experimental/m80_supervisor/test_supervise.py`, run separately after the regression: 22 passed, exit 0 (`reports/m83-prov/loader-qual.log`).
* **Count:** 3,626 + 61 (15 + 17 + 29) = 3,687, with 0 removed.
* **Thumb configuration:** the whole suite with `X100T_THUMB` set, 3,678 passed, 0 failed, 79 handled faults
  (`reports/m83-prov/thumb/thumb-regress.log`).

## Milestone 84 (2026-12-18/19)

* **Final regression** (default: Thumb-2 for the four files, playback hooks on; alone, faulthandler, guard 84):
  3,699 passed, 0 failed, 0 skipped, 943.98 s, exit 0 (`reports/m84-prov/final/`).
* **New:** `tests/test_m84_framing.py` (12: geometry table clips from the image, the 8 BL sites, opt-in switch,
  narrowing only mode 0 aspect 1 on LCD/finder/640 canvas, exact windows, shape within 1% of the JPEG, stock clips
  without a ratio).
* **Corrected:** `test_m80_playback.py::test_playback_hooks_are_opt_in` → `test_playback_hooks_follow_the_default`
  (M84 default; annotated).
* **Count:** 3,687 + 12 = 3,699, with 0 removed.
* **Handled faults:** 78, identical per test and innermost frame to M83's final regression. Input mutations: 0.
  `reports/framing-host/framing_host.exe` is the new test's host binary.
* **Attempt 1:** 1 failed, 3,698 passed (test_m82_smooth_skin source-line check broken by the framing patch). It was
  fixed in `still_effects.py` without changing the test, and is preserved in `m59-experimental/m84/attempts/final-regression-1`.
* **Outside `tests/`:** loader and supervisor, 22 passed, exit 0 (`reports/m84-prov/loader-supervisor.log`).
* **Earlier in M84:** the whole suite with the intended default set explicitly gave 3,687 passed, 0 failed
  (`reports/m84-prov/thumb/regress-D.log`).

## Milestone 85 (2026-12-19/20)

* **Final regression** (default: Thumb-2 for the four files, playback hooks on, framing off; alone, faulthandler, guard
  85): 3,752 passed, 0 failed, 0 skipped, 945.81 s, exit 0 (`reports/m85-prov/final/`).
* **New:** `tests/test_m85_framing.py` (13), `tests/test_m85_blocker_database.py` (23), `tests/test_m85_film_roll_model.py`
  (27).
* **Removed:** from `tests/test_m84_framing.py`, the 5 functions (10 collected tests) that tested the M84 routine
  removed with the hook move: the eight-site check, the six-ratio narrowing, the windows, the JPEG shape and the
  no-ratio check. Two stock-table checks are kept (annotated).
* **Corrected:**
  * `test_m77_naming_and_builds.py`, `test_m78_standing.py` and `test_m83_evidence.py` for the 28-record register
    (annotated);
  * `experimental/m63_loader/test_loader.py` for build 11 (the unknown build is now '12').
* **Count:** 3,699 − 10 + 63 = 3,752.
* **Handled faults:** 79, M82's final distribution exactly: `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`
  gives 11 here against 10 in M84; alone it gives 10 twice.
* **Input mutations:** 0 (23 generated test outputs, 5 temporary files). Taylor 27/27 sealed, tone 7 unchanged, Jake
  status identical.
* **Outside `tests/`:** loader and supervisor, 22 passed, exit 0 (`reports/m85-prov/loader-supervisor.log`).
* **After the regression:** the blocker register was regenerated for a B-10 evidence line, and its 23 tests passed. The
  standing documents were updated, and the standing set was rerun.

## Milestone 86 (2026-12-22)

* **Final regression** (new default: framing, playback icons and photo record on; alone, faulthandler, guard 86): 3,983 passed, 0 failed, 0 skipped, 0 input mutations; 79 handled emulator faults, the same as M85. Loader and supervisor: 22 passed.
* **New:** `tests/test_m86_*.py`. The inventory is in X100T_M86_FINAL_REGRESSION.md and X100T_M86_TEST_INVENTORY.md.
* **Corrected (annotated "M86 correction"):** `test_m84_framing.py` and `test_m85_framing.py` (framing is on by default);
  `test_m85_blocker_database.py`, `test_m77_naming_and_builds.py`, `test_m78_standing.py` and `test_m83_evidence.py` (29 records);
  `test_m85_film_roll_model.py` (loads M85's model by path); `experimental/m63_loader/test_loader.py` (build 12 registered).

## Milestone 87 (2026-12-24)

* **Final regression** (the new default with -Oz; alone, faulthandler, guard 87): 4,226 passed, 0 failed, 0 skipped; 78 handled faults, 0 tests removed, 243 added. Loader and supervisor 23 passed (X100T_M87_FINAL_REGRESSION.md).
* **New:** `tests/test_m87_*.py` with host programs in `tests/host/`. The inventory is in X100T_M87_FINAL_REGRESSION.md.
* **Corrected (annotated "M87 correction"):** tests of the menu, settings and memory that counted rows, pages or bytes; the blocker register's tests (31 records);
  `experimental/m63_loader/test_loader.py`. No comparison was loosened.
