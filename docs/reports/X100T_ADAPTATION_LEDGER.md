# X100T adaptation ledger

*FujiMod by Jake. Contributor work by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

Local development only, under the permission in `X100T_HEYTCHAP_AUDIT.md`. Not for publication or redistribution. Original files, branches and repositories are not modified.

| Adapted file | Source | Commit | Author | Changes | Status |
|---|---|---|---|---|---|
| `adapted/taylor/color-chrome/color_chrome.c`, `setting.c`, `row.S`, `include/` | `lib/color-chrome` (private source) on a private branch | `<private rev>` (library last changed `<private rev>`) | Taylor Chapman | None: exported unchanged | Runs as emulated ARM; byte-identical to the host law |
| `mod/x100t_chrome_pass.c`, `mod/x100t_chrome_entry.S` | Shape of `lib/still-passes/still_passes.c` (private source) on a private branch | `<private rev>` | Written for X100T after Taylor's design | Primary test only, no registry, no preview record, one run per session, X100T addresses | Study code |
| `fork/fujimod/crates/emulator-exr2-gpu/src/lib.rs`, `emulator-graphics/src/render.rs` | Jake's FujiMod at the workspace pin | `8ecd0309ec` | Jake | Control 2 tile upload added, and `copy_tile` | Local fork only |
| `adapted/taylor/grain/grain.c`, `grain_row.S`, `grain_shared.h`, `include/x70_grain.h` | `lib/grain` (private source) on a private branch | `<private rev>` | Taylor Chapman | None: exported unchanged. `x70mod.h` is an empty local stub | Runs as emulated ARM; equals the oracle |
| `adapted/taylor/grain/reference.py` | `tools/film_grain/reference.py` on a private branch | `<private rev>` | Taylor Chapman | None | Used as the exact reference |
| `src/x100t_dev/grain_reference.py` | Port of the file above | `<private rev>` | Written for X100T after Taylor's oracle | NumPy, tested equal | Study code |
| `mod/x100t_still_effects.c`, `mod/x100t_still_entry.S` | Shape of `lib/still-passes/still_passes.c` and `film-grain/grain.c` on a private branch | `<private rev>` | Written for X100T after Taylor's design | CPU0 only, no registry, X100T addresses, study settings | Study code |
| `adapted/taylor/halation/halation.c`, `setting.c`, `extract_row.S`, `include/`, `tests/oracle.py` | `lib/halation` (private source) on a private branch | `<private rev>` | Taylor Chapman | None: exported unchanged | Runs as emulated ARM; equals the oracle |
| `adapted/jake/record-memory/record_memory.c`, `include/x70_record_memory.h` | `lib/record-memory` (private source) on a private branch | `<private rev>` | Jake | None: exported unchanged | Runs as emulated ARM on X100T's stock tables |
| `adapted/x100t/shim/` | Header shapes from `app` (private source) | `<private rev>` | Written for X100T | Declarations only | Study code |
| `adapted/x100t/halation/` | `adapted/taylor/halation/` | `<private rev>` | Taylor Chapman, patch for X100T | RED colors, weights, radius, gains; oracle colors | Equals its oracle |
| `mod/x100t_fx_memory.c`, `.h` | Uses `lib/record-memory` | `<private rev>` | Written for X100T | Lease manager | Study code |
| `mod/x100t_fx_settings.c`, `.h` | Request sequence of `lib/cardio/cardio.c` (private source) | `<private rev>` | Written for X100T after Jake's design | Fixed binary record, no JSON layer | Study code |
| `src/x100t_dev/fx_menu.py` | Row idea from `lib/menu/README.md` (private source) | `<private rev>` | Written for X100T | Nodes cloned on X100T's 44-byte ABI | Study code |

## Nested menus, 2026-11-05

| Local file | Source | Commit | Author | Change |
|---|---|---|---|---|
| `adapted/taylor/icons/film-grain/icon.py` | `film-grain/icon.py` (private source) on a private branch | `<private rev>` | Taylor Chapman | None |
| `adapted/taylor/icons/halation/icon.py` | `halation/icon.py` (private source) on a private branch | `<private rev>` | Taylor Chapman | None |
| `adapted/taylor/icons/color-chrome/icon.py` | `color-chrome/icon.py` (private source) on a private branch | `<private rev>` | Taylor Chapman | None |
| `adapted/x100t/icons/generate.py`, `*.gvff` | Uses the three motifs and `lib/resources/plate_icon.py` (private source) | Local | Bryce Joles | Writes vector files; adds the FX Blue motif |
| `x100t_fx_row_grid` in `mod/x100t_fx_settings.c` | Idea from `x70_resources_tree_row_resource` in `lib/resources/resources.c` (private source) | Main | Jake | Rewritten for X100T addresses; no X70 struct offsets |

Local only. Not published, committed or uploaded.

## C1–C7, 2026-11-05

| Local file | Source | Commit | Author | Change |
|---|---|---|---|---|
| `mod/x100t_fx_profiles.c` | Design of `x70_stock_choice_copy_profile` in `lib/resources/stock_choice_persistence.c` (private source), and `recipes_stock_edited` in `recipes/settings.c` (private source) | Main | Jake | New code for X100T's lifecycle and addresses |
| Storage in `mod/x100t_fx_settings.c` | Read-back idea from `lib/cardio-replace` (private source) on a private branch | `<private rev>` | Taylor Chapman | Two alternating files instead of a temporary file |
| Field names in `mod/x100t_fx_settings.h` | `lib/settings/schemas/recipe.schema.json` (private source) on a private branch | `<private rev>` | Taylor Chapman | Names only |

Local only. Not published, committed or uploaded.

## Film display, recipes and card films, 2026-11-06

| Local file | Source | Commit | Author | Change |
|---|---|---|---|---|
| `mod/x100t_fx_recipes.c` | Layout and rules of `recipes` (private source), `lib/film-storage` (private source), `lib/films/identity` (private source) | Main | Jake | New reader; `jsmn.h` included unchanged from `lib/settings/generated` (private source) |
| Keys in `mod/x100t_fx_recipes.c` | `recipe.schema.json` on a private branch | `<private rev>` | Taylor Chapman | `halation_strength`, `halation_color` added here |
| `numbered_icon` in `src/x100t_dev/film_assets.py` | `custom_icon` in `lib/films/generate.py` (private source) | Main | Jake | Numerals instead of the star |
| `x100t_fx_row_value`, `x100t_fx_tree_item` | `x70_resources_tree_aligned_resource` in `lib/resources/resources.c` (private source) | Main | Jake | New code for X100T |

Local only. Not published, committed or uploaded.

## Recipes, card films and parsers, 2026-11-06

All work is local, in `<PRIVATE_CHECKOUT>`. Reference files were read from the workspace copies. Nothing was changed in the reference checkout.

| Local file | Consulted | Author | Change |
|---|---|---|---|
| `mod/x100t_fx_recipes.c` | `recipes/settings.c` (private source), `format.c`, `lib/settings/json.c`, `lib/settings/schemas/*.json`, `lib/film-storage/film_parse.c` at `<private rev>` | Written for X100T after Jake's design | Native groups, availability gates, strict parser, `base`, overrides, missing film fallback |
| `mod/x100t_fx_directory.c` | `lib/directory/directory.c` (private source) at `<private rev>` | Written for X100T after Jake's design | Files only, fixed report, not joined to the loader |
| `mod/x100t_fx_profiles.c` | `recipes/settings.c` (private source) | Written for X100T | White balance shift preview and restore |
| `src/x100t_dev/film_sources.py` | `lib/films/generate.py` (private source), `tools/film_sim_recipes.py` at `<private rev>` | Written for X100T after Jake's generator | X100T data, same row rules; output is local build data |
| `tests/host/parser_host.c`, `tests/test_parser_host.py` | None | Written for X100T | Host build of the parsers with sanitizers |
| `tests/test_recipe_groups.py` | `recipes/settings.c` (private source) | Written for X100T | Static and recorded checks |

Addresses and contracts are in `X100T_NATIVE_RECIPE_COVERAGE.md`, `X100T_STOCK_FILM_SOURCES.md`, `X100T_DIRECTORY_INTERFACE.md` and `X100T_PARSER_AUDIT.md`.

## Manual ISO, 2026-11-06

Consulted read only, as workspace copies at `<private rev>`: `recipes/settings.c` (private source), `NOTES.md`, `app/settings/ui_apply_setting.c` (private source), `app/ui/record/ui_record_setting_values.c` (private source), `ui_record_mode_settings.c`. X70 was a lead only: every address here was found and read on X100T.

| Local file | Author | Change |
|---|---|---|
| `mod/x100t_fx_recipes.c`, `.h` in `x100t_fx_settings.h` | Written for X100T after Jake's design | `iso`, apply order, batched writes, status words |
| `mod/x100t_fx_profiles.c` | Written for X100T | Film moved into the recipe step, flush after shift restore |
| `mod/x100t_fx_settings.c` | Written for X100T | ISO readback; DR row diagnostic is a test build only |
| `src/x100t_dev/iso_trace.py` | Written for X100T after `entry_tracer.py` | Stock traces, emulator only |
| `tests/test_iso_recipe.py`, additions to `tests/test_parser_host.py` | Written for X100T | ISO tests |

## Milestone 08, 2026-11-10

Upstream FujiMod was read at `499993934d` in `<HOME>\Documents\Fuji-X100T\upstream\fujimod`, outside both trees. No upstream file was copied. The snapshot has no license file; see `X100T_UPSTREAM_EXR2_AUDIT.md`.

| Local file | Author | Change |
|---|---|---|
| `mod/x100t_fx_recipes.c`, `mod/x100t_fx_settings.h` | Written for X100T after Jake's schema | Auto ISO selection and presets; all-or-nothing recall with saved values |
| `mod/x100t_fx_profiles.c` | Written for X100T | Effects follow the slot when a recipe rolls back |
| `mod/x100t_fx_settings.c` | Written for X100T | Preset readback, plain profile reads only |
| `src/x100t_dev/iso_trace.py` | Written for X100T | `film`, `auto`, `registers` modes |
| `tests/conftest.py`, `pytest.ini` | Written for X100T | `boots`, `replay`, `host` marks |
| `tests/test_auto_iso.py`, additions to `test_parser_host.py` | Written for X100T | Auto ISO and regression tests |

## Milestone 09, 2026-11-10

No upstream file was copied. Jake's sources were read, not changed: `lib/resources/README.md` (private source) and `stock_choice_persistence.c` (stock choice semantics), `decomp/mods/lib/settings/schemas/*.json` (schemas), `recipes` (private source) (EV handling), `controls/DESIGN.md` (private source) (dial mechanism). The emulator fork at `8ecd0309` was read for its checkpoint implementation and not changed.

| Local file | Author | Change |
|---|---|---|
| `src/x100t_dev/board_checkpoint.py` | Written for X100T | Checkpoint lifecycle on Jake's keyframes: readiness, digest, validated restore, host key state, dispose |
| `src/x100t_dev/still_effects.py` | Written for X100T | `drive`, `make_parser`, `card_for`, `settings_for` lifted out of `main`; behavior unchanged, confirmed by the fresh regression |
| `mod/x100t_fx_recipes.c` | Written for X100T after Jake's schema | `stock_choices` validated to Jake's schema, entries kept and never applied; EV validated and unsupported; fault points for simulation only |
| `mod/x100t_fx_settings.h` | Written for X100T | `retained_choices` in the former padding byte; record still 36 bytes |
| `reports/checkpoint_qualify.py`, `checkpoint_inventory.py`, `fail_batch.py`, `fail_compare.py` | Written for X100T | Qualification runners |
| `reports/regress_batch.py`, `regress_compare.py` | Written for X100T | Run prefix argument; three milestone 09 runs |
| `tests/test_board_checkpoint.py`, `test_recipe_transactions.py`, additions to `test_parser_host.py` | Written for X100T | Checkpoint, fault and parser tests |

## Milestone 10, 2026-11-10

No upstream file was copied. Jake's sources were read, not changed: `lib/film-storage/film_loader.c` and `film_parse.c` (name rule, duplicates, order), `lib/films/identity/identity.c` and `film_user.c` (recipe names for card films), `lib/films/generate.py` (IDs 200–215), `film-editor/` and `lib/menu` (sizes), `research/exr2-usb-boot.md`, `exr-xpp-sd-boot.md`, `bulk-ram/README.md`, `boot-entry-paths.md` (boot classification).

| Local file | Author | Change |
|---|---|---|
| `mod/x100t_fx_directory.c` | Written for X100T after Jake's `lib/directory` and `film_file_id` | Card film discovery |
| `mod/x100t_fx_recipes.c` | Written for X100T after Jake's schema | Loader driven by discovery; recipe card film names; idempotent load |
| `mod/x100t_fx_settings.c` | Written for X100T | Load gate (REC and media check) |
| `mod/x100t_film_processing.h`, `mod/x100t_still_entry.S` | Written for X100T | Capacity parameter; tile icon bound 64 |
| `src/x100t_dev/still_effects.py`, `film_assets.py`, `film_processing_mod.py` | Written for X100T | Capacity variable, new state offsets, `--reload`, `--card-fault`, capacity check |
| `reports/discovery_batch.py`, `discovery_compare.py`, `storage_batch.py`, `storage_compare.py`, `cp15_census.py`, `mmio_writers.py`, `dma_mappings.py`, `test_inventory.py` | Written for X100T | Runners and analyses |
| `tests/test_card_discovery.py`, `test_card_film_library.py`, `test_board_checkpoint_host.py`; `tests/host/parser_host.c` | Written for X100T | Host and replay tests |

## Milestone 11, 2026-11-11

No upstream file was copied. Emulator source read, not changed: `crates/emulator-ip/src/sdhci/host.rs` (SD fault path), `crates/emulator-cpu-unicorn` (restore and TLB tests).

| Local file | Author | Change |
|---|---|---|
| `mod/x100t_fx_directory.c` | Written for X100T | Walk bound 1,024 |
| `src/x100t_dev/film_assets.py` | Written for X100T after Jake's custom-icon method | Seven-segment numbers for slots 5–16, one record shape |
| `reports/m11_crash_probe.py`, `m11_crash_bisect.py`, `m11_fresh_card.py`, `m11_stress.py`, `m11_sd_fault.py` | Written for X100T | Investigations |
| `tests/test_card_film_icons.py`, `test_m11_records.py`, `tests/conftest.py` | Written for X100T | Tests and tier registration |

## Milestone 12, 2026-11-11

No upstream file was copied. Upstream read, not changed: none beyond milestone 11.

| Local file | Author | Change |
|---|---|---|
| `src/x100t_dev/film_assets.py` | Written for X100T after Jake's custom-icon method | 3 × 5 block numerals from the canister interior (default), seven-segment kept selectable |
| `reports/m12_q_render.py`, `m12_surfaces.py`, `m12_life.py`, `m12_life_compare.py`, `m12_menu_cost.py` | Written for X100T | Renders, lifecycle, comparisons with negative controls, menu cost |
| `reports/m11_crash_bisect.py` | Written for X100T | Modes `restore-at` and its settle-only control |
| `reports/native-recipes/m12/*.json` | Written for X100T | Lifecycle and directory-fault cards |
| `tests/test_card_film_icons.py`, `test_card_discovery.py`, `test_m12_records.py`, `tests/conftest.py` | Written for X100T | Block-font geometry, shuffled-order discovery, replays, tier registration |

## Milestone 13, 2026-11-11

No upstream file copied. No camera, no boot file, no installable firmware. Read-only: `firmware/x100t/1.11/{facts,sd-boot}.json`, the X70-captured EXR II ROM, and research notes. New files are reports and one static test; no mod source changed.

| Local file | Author | Change |
|---|---|---|
| `reports/m13_boot_static.py` | Written for X100T | Static boot-header/loader facts, hash-checked |
| `tests/test_m13_boot_static.py`, `tests/conftest.py` | Written for X100T | Host static boot tests, tier registration |
| `X100T_M13_*.md` (13 reports) | Written for X100T | Boot chain, ROM gap, SD boot, FF80, memory map, DMA, MPU/cache, mod layout, recovery matrix, safety case, validation plan, crash status, final report |

## Milestone 14, 2026-11-11

No upstream file copied; no non-open firmware-mod code copied. No camera, no boot file, no installable firmware. Read-only: `firmware/x100t/1.11/{facts,sd-boot,firmware}.json`, the X70-captured EXR II ROM, public FujiMod/fffw pages, research notes. New files are reports, three static scripts and one host test; no mod source changed (only `tests/conftest.py` tier registration).

| Local file | Author | Change |
|---|---|---|
| `reports/m14_initialization_map.py`, `m14_allocator_intervals.py` | Written for X100T | Startup-init and allocator-reachability scanners with negative controls |
| `reports/m14_dma_intervals.json`, `m14_overlay_occupancy.json`, `m14_persistence_regions.json`, `m14_memory_timeline.json`, `m14_allocator_*.{json,csv}`, `m14-init/initialization_map.json` | Written for X100T | Machine-readable analysis data |
| `tests/test_m14_controls.py`, `tests/conftest.py` | Written for X100T | Host negative controls, tier registration |
| `X100T_M14_*.md` (18 reports) | Written for X100T | Phase 0 close-out deliverables |

## Milestone 15, 2026-11-11

No upstream file copied; no non-open firmware-mod code copied. No camera, no boot file, no installable firmware, no modified update package. Read-only firmware/research/public sources. New files are reports, two static scripts and one host test; no mod source changed (only `tests/conftest.py` tier registration).

| Local file | Author | Change |
|---|---|---|
| `reports/m15_effaddr_provenance.py`, `m15_allocator_closure.py` | Written for X100T | Effective-address provenance + allocator-closure scanners with negative controls |
| `reports/m15-prov/*.json` | Written for X100T | Provenance, allocator, DMA, cache, updater, host-crash data |
| `tests/test_m15_controls.py`, `tests/conftest.py` | Written for X100T | Host negative controls, tier registration |
| `X100T_M15_*.md` (14 reports) | Written for X100T | M15 deliverables |

## Milestone 16, 2026-11-11

No upstream file copied; no non-open firmware-mod code copied. No camera, no boot file, no installable firmware, no modified update package. Read-only firmware/research/public sources. New files are reports, three static scripts and one host test; no mod source changed (only `tests/conftest.py` tier registration).

| Local file | Author | Change |
|---|---|---|
| `reports/m16_effective_address_dataflow.py` | Written for X100T | Effective-address decomposition (value lattice + provenance tags), negative controls |
| `reports/m16_allocator_triage.py` | Written for X100T | Reproducible allocator clustering by mutated global |
| `reports/m16_dma_provenance.py` | Written for X100T | DMA master location + matrix |
| `reports/m16-prov/*.json[l]` | Written for X100T | Machine-readable evidence |
| `tests/test_m16_controls.py`, `tests/conftest.py` | Written for X100T | Host negative controls, tier registration |
| `X100T_M16_*.md` (16 reports) | Written for X100T | M16 deliverables |

## Milestone 17, 2026-11-11

No upstream file copied; no non-open firmware-mod code copied. No camera, no boot file, no installable firmware. New files are reports, a tool package (`reports/m17_tools/`) and one host test; no mod source changed (only `tests/conftest.py` tier registration).

| Local file | Author | Change |
|---|---|---|
| `reports/m17_tools/interval_domain.py` | Written for X100T | Sound 32-bit abstract value domain + candidate overlap by byte footprint |
| `reports/m17_tools/m17_effective_address.py` | Written for X100T | CFG abstract interpreter (worklist + widening) |
| `reports/m17_tools/m17_fixture_oracle.py` | Written for X100T | Independent ARM reference decoder for fixtures |
| `reports/m17-prov/*.json[l]` | Written for X100T | Machine-readable evidence + schema |
| `tests/test_m17_controls.py`, `tests/conftest.py` | Written for X100T | 11 adversarial controls, tier registration |
| `X100T_M17_*.md` (18 reports) | Written for X100T | M17 deliverables |

## Milestone 18, 2026-11-12

No upstream file copied; no non-open firmware-mod code copied. No camera, no boot file, no installable firmware. New files are reports, an `m18_tools/` package and one host test; no mod source changed (only `tests/conftest.py` tier registration).

| Local file | Author | Change |
|---|---|---|
| `reports/m18_tools/m18_effective_address.py` | Written for X100T | Interprocedural abstract interpreter (CFG fixpoint + immutable-firmware points-to + exact-return summaries) |
| `reports/m18_tools/witness_checker.py` | Written for X100T | Independent NO_OVERLAP proof-witness checker |
| `reports/m18-prov/*.json[l]` | Written for X100T | Reconciliation, summary, witnesses, reasons, schema, manifest |
| `tests/test_m18_controls.py`, `tests/conftest.py` | Written for X100T | 12 controls (witness checker, interprocedural, mutation/metamorphic), tier registration |
| `X100T_M18_*.md` (18 reports) | Written for X100T | M18 deliverables |
| `reports/m19_tools/m19_effective_address.py` | Written for X100T | M18 interpreter + post-indexed-access soundness fix (MEM operand at any position) |
| `reports/m19-prov/*.json[l]` | Written for X100T | Record-level reconciliation, corrected summary (pop. 288,356), witnesses, reasons |
| `tests/test_m19_controls.py` | Written for X100T | 6 controls (post-indexed coverage, mutable-load-is-TOP, no-writer≠immutable, full-width boundary) |
| `X100T_M19_*.md`, `X100T_MILESTONE19_FINAL_REPORT.md` (19 reports) | Written for X100T | M19 deliverables |
| `reports/m20_tools/arm_memory_oracle.py` | Written for X100T | Encoding-level ARM memory-effect oracle (independent of Capstone operands) |
| `reports/m20_tools/{isa_census,census_diff,m20_effective_address,witness_checker_v2,memory_effect_schema}.py` | Written for X100T | ISA surface, differential census, reconciled effective-address, witness checker v2, schema |
| `reports/m20-prov/*.json[l]` | Written for X100T | ISA surface, census, reconciliation, PC-relative, effaddr, MAY_OVERLAP, provenance, witnesses, schema |
| `tests/test_m20_{oracle,census,controls}.py` | Written for X100T | 36 controls (synthetic ISA coverage, census reconciliation, corruption/monotonicity) |
| `X100T_M20_*.md`, `X100T_MILESTONE20_FINAL_REPORT.md` (18 reports) | Written for X100T | M20 deliverables |
| `reports/m21_tools/{effect_census,build_tracker}.py` | Written for X100T | End-to-end oracle effect census (closes 40,827 blind spot) + FujiMod tracker builder |
| `reports/m21-prov/*.json[l]` | Written for X100T | Effect census, undecodable classification, witnesses+validation, tracker DB, feature roadmap, population reconciliation |
| `tests/test_m21_{effect_census,tracker}.py` | Written for X100T | 14 controls (end-to-end enumeration, undecodable-havoc, one-to-many, tracker integrity) |
| `X100T_M21_*.md`, `X100T_MILESTONE21_FINAL_REPORT.md` (18 reports) | Written for X100T | M21 deliverables |
| `reports/m22_tools/{effect_records,witness_checker_effect,build_tracker_m22}.py` | Written for X100T | Per-effect census + conservation, effect-level witness checker, fetched-tracker DB builder |
| `reports/m22-tools/fujimod_checker/*.json` | Fetched from fujimod.com (2026-11-12) + classified | Raw fetch + legacy-71 + current-115 snapshots |
| `reports/m22-prov/*.json[l]` | Written for X100T | Effect records summary+sample, witnesses+validation, memory safety, tracker DB |
| `tests/test_m22_{effect_records,tracker}.py` | Written for X100T | 13 controls (conservation, effect witness, monotonicity, tracker integrity) |
| `X100T_M22_*.md`, `X100T_MILESTONE22_FINAL_REPORT.md` (7 reports) | Written for X100T | M22 deliverables |
| `reports/m23_tools/decoder_crosscheck.py` | Written for X100T | Independent second-decoder completeness cross-check + Thumb categorization of undecodable words |
| `reports/m23-prov/*.json` | Written for X100T | Cross-check, candidate-literal alignment, tracker diff, 5k witnesses+validation |
| `tests/test_m23_crosscheck.py` | Written for X100T | 7 controls (0-miss completeness, 605,099 reconciliation, VFP stride, literals-not-pointers, tracker preservation) |
| `X100T_M23_*.md`, `X100T_HARDWARE_SAFETY_CASE.md`, `X100T_FEATURE_ROADMAP.md`, `X100T_MILESTONE23_FINAL_REPORT.md` | Written for X100T | M23 deliverables |
| `reports/m24-prov/*.json` | Written for X100T | ORACLE_ONLY audit, candidate-literal data-flow + construction uses, bounded points-to/DMA |
| `tests/test_m24_dataflow.py` | Written for X100T | 6 controls (data-as-code, literals-no-pointer, no-unsound-shrink, metamorphic, negative, split-stable) |
| `X100T_M24_*.md`, `X100T_MILESTONE24_FINAL_REPORT.md` (6 reports) | Written for X100T | M24 deliverables |
| `reports/m25_tools/*.py` | Written for X100T | Upstream unit cross-check loader, coprocessor field classifier, ORACLE_ONLY audit, pointer-scope scanner/explorer, scope-extension census, census annotation, tracker builder |
| `reports/m25-prov/upstream/*` | Fetched read-only from GitHub (fujimod GPL-2.0, fujihack GPL-3.0, fffw MIT) | Commit/issue metadata and four fujimod X100T generated fact files, for analysis with attribution; not redistributed |
| `src/x100t_dev/recipe_editor.py` | Written for X100T | Host-only recipe editor for the emulator mod's card layout |
| `tests/test_m25_{analysis,recipe_editor}.py` | Written for X100T | Adversarial analysis controls and recipe-editor acceptance tests (real parser as oracle) |
| `reports/m22_tools/effect_records.py` (modified) | Written for X100T | CLI now requires --out-dir, adds --witness-cap (M23 incident root cause) |
| `X100T_M25_*.md` (9 reports) | Written for X100T | M25 deliverables |
| `reports/m26_tools/*.py` | Written for X100T | Oracle v2, transfer v2, paired recount, interprocedural pointer explorer, recipe recall batch, tracker builder, pending-witness split |
| `reports/m26-prov/*` | Written for X100T | Recount records and attribution, invalidated attempt 1, watchlist, pointer records (final plus 4 superseded runs), recipe-recall card specs, tracker, pending-witness list, upstream heads |
| `src/x100t_dev/recipe_editor.py` (extended) | Written for X100T | `CardLayout.card_spec()`, `Recipe.exif_summary()` prototype, `Recipe.stock_rule_warnings()` |
| `tests/test_m26_{analysis,recipe_recall}.py` | Written for X100T | Adversarial analysis controls; editor-to-emulator recipe recall (replay tier) |
| `reports/m22_tools/effect_records.py` (modified again) | Written for X100T | Refuses to overwrite existing outputs without --force |
| `X100T_M26_*.md` (7 reports) | Written for X100T | M26 deliverables |
| `reports/m27_tools/*.py` | Written for X100T | Independent witness checker, oracle v3 (block direction), controlled block-direction recount, tracker builder |
| `reports/m27-prov/*` | Written for X100T (upstream subfolder: fetched read-only) | Witness records (plus the superseded v2-oracle run), block-direction records, menu-ABI peeks and disassembly, tracker. `upstream/`: PR metadata, comments, commits and files. FujiMod files are GPL-2.0. the private upstream repository files are from a **private, unlicensed** repository, kept locally for comparison only and never redistributed. |
| `src/x100t_dev/menu_abi.py` | Written for X100T | Independent derivation of the X100T menu node and cursor ABI. Facts agree with draft a private upstream change (andywot); no code reused. |
| `src/x100t_dev/still_effects.py` (modified) | Written for X100T | `--peek`: read-only memory read after a run |
| `tests/test_m27_{menu_abi,witness_independent,recipe_regression}.py` | Written for X100T | 13 + 31 + 5 tests |
| `X100T_M27_*.md` (4 reports) | Written for X100T | M27 deliverables |
| `reports/m28_tools/*.py` | Written for X100T | Callee-save auditor, held-site table, MMIO census, unresolved-value table and reader follow-up, tracker builder, end record |
| `reports/m28-prov/*` | Written for X100T | Held sites, MMIO census, language-bank hazard, unresolved values, follow readers, hide-films specs, tracker, pre-change copies of the mod and checker |
| `mod/x100t_fx_recipes.c` (modified) | Written for X100T | hide-films for card films in the FujiMod `films.hidden` format (specification read from the private upstream repository `hide-films` (private source), private: no code reused) |
| `src/x100t_dev/still_effects.py` (modified) | Written for X100T | Read-only `pickers` report and a `RELOAD` drive token |
| `reports/m27_tools/witness_independent.py` (modified) | Written for X100T | `svc`/`bkpt` treated as calls (0 result changes) |
| FujiMod `catalog/soc/exr2/soc.json` (read) | GPL-2.0, Jake Teton-Landis | Block names for the MMIO census; read in place at the submodule pin `8ecd0309`, not copied |
| `tests/test_m28_{gates,hide_films}.py` | Written for X100T | M28 tests |
| `X100T_M28_*.md` (8 reports) | Written for X100T | M28 deliverables |
| `reports/m29_tools/*.py` | Written for X100T | Regions, retained census, table-copy model, sentinel and write/function watch sessions, preservation trace, unresolved re-sort, tracker, end record |
| `reports/m29-prov/*` | Written for X100T | Census, table model, watches, trace, hide-films specs, upstream summary, killed attempt-1 logs, crash logs, pre-change mod copy |
| `mod/x100t_fx_recipes.c` (modified) | Written for X100T | hide-films for built-in films (FujiMod `films.hidden` format; no code reused) |
| `tests/test_m29_{gates,hide_builtin}.py` | Written for X100T | M29 tests |
| `X100T_M29_*.md` (5 reports) | Written for X100T | M29 deliverables |
| `reports/m30_tools/*.py` | Written for X100T | NAND reader model, 46-value deep exploration, scenario session, tracker, end record |
| `reports/m30-prov/*` | Written for X100T | NAND model and contexts, MMIO value classification and writer contexts, scenarios, values table, page cards, upstream heads, pre-change editor copy |
| `src/x100t_dev/hide_films_page.py`, `recipe_exif.py` | Written for X100T | HIDE FILMS page model; recipe-EXIF host transform (Exif ImageDescription per the TIFF/Exif standard; no code reused) |
| `src/x100t_dev/recipe_editor.py` (modified) | Written for X100T | `CardLayout.save` keeps other SETTINGS.JSN sections |
| `tests/test_m30_{gates,features}.py` | Written for X100T | M30 tests |
| `X100T_M30_*.md` (4 reports) | Written for X100T | M30 deliverables |

| `reports/m31_tools/*.py` | Written for X100T | M31 ledger, tracker, end record |
| `tests/test_m31_{gates,features,scenarios}.py` | Written for X100T | M31 tests |
| `src/x100t_dev/still_effects.py` `--watch-ranges` | Written for X100T; uses FujiMod's native memory-watch API (read only) | M31 |
| `src/x100t_dev/hide_films_page.py` ID check | Written for X100T | M31 fix |
| `X100T_M31_*.md` (8 reports) | Written for X100T | M31 deliverables |

| `reports/m32_tools/*.py` | Written for X100T | M32 freeze, scenarios, strict ledger, reader trace, value reproduction, tracker, end record |
| `tests/test_m32_{gates,features,scenarios}.py` | Written for X100T | M32 tests |
| `reports/m32-prov/dma_masters.json` | Facts read from FujiMod's EXR II catalog (GPL-2.0, Jake Teton-Landis); no code copied | M32 Gate 3 |
| `X100T_M32_*.md` (6 reports) | Written for X100T | M32 deliverables |

| `mod/x100t_fx_recipes.c`, `x100t_fx_profiles.c`, `x100t_fx_settings.h` (`fx_film_rows_follow`) | Written for X100T | M33 hide-films picker fix |
| `src/x100t_dev/card_exchange.py` | Written for X100T; own format, no upstream code | M33 prototype |
| `reports/m33_tools/*.py`, `tests/test_m33_{features,scenarios}.py` | Written for X100T | M33 |
| `reports/m33-prov/upstream/` | Facts from read-only `gh api` (the private upstream repository private: facts only; FujiMod GPL-2.0; FujiHack GPL-3.0) | M33 audit |

| `src/x100t_dev/recipe_editor.py`, `recipe_exif.py` (card-film recipes) | Written for X100T; naming rule from the mod source | M34 |
| `reports/m34_tools/movie_warp.py` | Written for X100T; FujiMod warp.rs rule (GPL-2.0) re-expressed as data checks, attributed | M34 |
| `reports/m34_tools/*.py`, `tests/test_m34_{gates,features,scenarios}.py` | Written for X100T | M34 |

| `mod/x100t_fx_profiles.c` (`x100t_fx_context` rows follow on close) | Written for X100T | M35 hide-films fix |
| `reports/m35_tools/*.py`, `tests/test_m35_{gates,scenarios}.py` | Written for X100T | M35 |
| `reports/m35-prov/upstream/` | Facts from read-only `gh api` on FujiMod #378/#379 (GPL-2.0); nothing copied or built | M35 audit |

| `mod/x100t_fx_recipes.c`, `x100t_fx_profiles.c`, `x100t_fx_settings.h` (`fx_film_rows_follow_slot`) | Written for X100T | M36 edited-slot rows fix |
| `reports/m36_tools/*.py`, `tests/test_m36_{gates,scenarios}.py` | Written for X100T | M36 |
| `reports/m36-prov/upstream/` | Facts from read-only `gh api` (FujiMod GPL-2.0); upstream source recorded by hash and cited lines only | M36 audit |

| `src/x100t_dev/still_effects.py` (`SLOTS` read-only drive token) | Written for X100T | M37 picker state |
| `reports/m37_tools/*.py`, `tests/test_m37_{gates,scenarios}.py` | Written for X100T | M37 |

| `mod/x100t_fx_recipes.c` (`x100t_fx_slot_icon`, `setting_children`) | Written for X100T | M38 slot-list icon fix |
| `src/x100t_dev/still_effects.py` (slot hooks; `WATCH_ROWS`/`WATCH_END` read-only tokens) | Written for X100T | M38 |
| `reports/m38_tools/*.py`, `tests/test_m38_{gates,scenarios}.py` | Written for X100T | M38 |

| `src/x100t_dev/recipe_library.py` (`x100t-recipe-library-1`) | Written for X100T; concept from the FujiMod manual, nothing copied | M39 host recipe library |
| `reports/m39_tools/*.py`, `tests/test_m39_{gates,scenarios,recipe_library}.py` | Written for X100T | M39 |
| `reports/m39-prov/parity/` | Facts from read-only reading of fujimod.com and github.com/justjake/fujimod; paraphrased | M39 parity inventory |

| `src/x100t_dev/emulator_identity.py`, `launch.py`, `x100t-run.sh`, `shims/sitecustomize.py` hook | Written for X100T | M40 emulator identity |
| `src/x100t_dev/recipe_browser.py`, `host_grain.py` | Written for X100T; concepts from the FujiMod manual, nothing copied | M40 host features |
| `reports/m40_tools/*.py`, `tests/test_m40_*.py` | Written for X100T | M40 |
| `reports/m40-prov/upstream/` | Facts from read-only `gh api` on the private upstream repository and fujimod PRs; descriptions and file lists only, no source | M40 reconciliation |
| `reports/m41_tools/x100t_fact_package.py`, `integrity_check.py`, `write_end_record.py`, `tests/test_m41_fact_package.py` | Written for X100T; applies upstream's documented layout rule independently, nothing copied | M41 |
| `reports/m41-prov/upstream/reads.json` | Identities and address facts from read-only `gh api` reads of the private upstream repository `main` and a private upstream change; no file content | M41 contribution |
| `src/x100t_dev/code_buffer_commit.py` | Written for X100T runs; works around a defect observed in the vendored Unicorn's Windows code-buffer handler (read only, not copied or modified) | M42 crash fix |
| `reports/m42_tools/*.py`, `tests/test_m42_native_and_film.py` | Written for X100T; the compatibility evaluator model follows the X70 evaluator's decomp as a fact source (read only, no code copied) | M42 |
| `adapted/taylor/grain/` (unchanged) | Taylor Chapman's grain, built into the emulator mod for the native GRAIN setting with Bryce's permission (M43); not copied into our sources | M43 native grain |
| `reports/m43_tools/*.py`, `tests/test_m43_grain_and_sizes.py`; `code_buffer_commit.py` gate; `still_effects.py` runtime record | Written for X100T | M43 |
| `adapted/taylor/color-chrome`, `adapted/taylor/halation`, `adapted/x100t/halation` (unchanged) | Taylor Chapman's Color Chrome/FX Blue and halation (with our X100T adaptation), built into the emulator mod with Bryce's permission (M44); not copied into our sources | M44 native effects |
| `src/x100t_dev/test_chart.py`, `reports/m44_tools/*`, `tests/test_m44_effects.py`; `FX_PITCH` in `mod/x100t_still_effects.c`; `--chart` in `still_effects.py` | Written for X100T | M44 |
| `src/x100t_dev/chart_route.py`, `test_chart.film_scene`, `--film-scene` and `WATCH:` drive tokens, `two_boot` clock option, `reports/m45_tools/*`, `tests/test_m45_reliability.py`; clock seed in `mod/x100t_still_effects.c` | Written for X100T | M45 |
| `adapted/x100t/halation/tests/oracle.py` (imported, unchanged) | Taylor Chapman's halation oracle, authorized (M44), used to classify flooding | M45 |
| `src/x100t_dev/fx_menu.py` (FILM EFFECTS pages, sixth tab, tab icons), `src/x100t_dev/fx_value_extents.json`, menu installs in `src/x100t_dev/still_effects.py`, `FilmMenu.change` guard, page/tab/title/OK/screen code in `mod/x100t_fx_settings.c` and `mod/x100t_still_entry.S`, `reports/m46_tools/*`, `tests/test_m46_menu_architecture.py` | Written for X100T | M46 |
| Tab-6 icons | Derived at plan time from stock X100T 1.11 bitmaps (tab-5 icons and digit `0x7a6`); no bitmap bytes are stored in our sources | M46 |
| `mod/x100t_clarity.c`, `mod/x100t_clarity.h` (CLARITY, original), halation SIZE/ULTRA extension in `mod/x100t_still_effects.c`, storage keys 6-7 in `mod/x100t_fx_settings.*`, recipe keys in `mod/x100t_fx_recipes.c`, menu rows in `src/x100t_dev/fx_menu.py`, `reports/m47_tools/*`, `tests/test_m47_effects.py` | Written for X100T | M47 |
| `adapted/taylor/halation`, `adapted/x100t/halation` (unchanged) | Taylor Chapman's halation and our adaptation, authorized (M44); SIZE and ULTRA are our configuration extensions, not edits to them | M47 |
| `mod/x100t_clarity.c` (M48 restructuring), FILM EFFECTS RESET in `mod/x100t_fx_settings.c`, `mod/x100t_still_entry.S`, `src/x100t_dev/fx_menu.py`, `src/x100t_dev/still_effects.py`, `reports/m48_tools/*`, `tests/test_m48_*.py`, `tests/host/*` | Written for X100T; `tests/host/clarity_m47_reference.c` is our own sealed M47 source | M48 |
| Native recipe library in `mod/x100t_fx_recipes.c`, `mod/x100t_fx_directory.c`, `mod/x100t_fx_settings.*`, `mod/x100t_still_entry.S`, `src/x100t_dev/fx_menu.py`, `src/x100t_dev/still_effects.py` (incl. read-only `--scan-exif`), `adapted/x100t/icons/recipes_icon.py` and `recipes.gvff`, `reports/m49_tools/*`, `tests/test_m49_library.py` | Written for X100T; card layout after Jake's FujiMod; plate template from the private upstream repository `plate_icon` (read only) | M49 |
| Recipe save and favorites in `mod/x100t_fx_recipes.c`, action rows in `mod/x100t_fx_settings.*`, `mod/x100t_fx_directory.c`, `mod/x100t_still_entry.S`, `src/x100t_dev/fx_menu.py`, `src/x100t_dev/still_effects.py` (actions table, `RCUTn`), `reports/m50_tools/*`, `tests/test_m50_recipes.py` | Written for X100T; SETTINGS.JSN and recipe layout after Jake's FujiMod | M50 |
| Memory layout model and checks `src/x100t_dev/memory_layout.py`, size-optimized management build and opt-in spill section in `src/x100t_dev/still_effects.py`, `reports/m51_tools/*`, `tests/test_m51_memory.py` | Written for X100T; the spill range is itsties' upstream claim, tested independently, not copied | M51 |
| PROVIA-relative film transfer `src/x100t_dev/film_transfer.py`, `recipes_source(relative)` in `src/x100t_dev/film_processing_mod.py`, `reports/m52_tools/*`, `tests/test_m52_films.py` | Written for X100T on Jake's extractor and fit(); the shared-film principle also appears in Christopher Rudmin's upstream X70 mapping, which was read, not copied | M52 |
| DUPLICATE and DELETE RECIPE in `mod/x100t_fx_recipes.c`, `mod/x100t_fx_settings.*`, `mod/x100t_still_entry.S`, `src/x100t_dev/fx_menu.py`; the save-media power-off fix in `src/x100t_dev/still_effects.py`; `reports/m53_tools/*`, `tests/test_m53_recipes.py` | Written for X100T; stock delete located by matching FujiMod's X70 decomp (read only) | M53 |
| LIGHT LEAKS engine `mod/x100t_light_leaks.*` and its still-pass stage in `mod/x100t_still_effects.c`; drive keys `CURSOR`, `LEAKS` in `src/x100t_dev/still_effects.py`; `reports/m54_tools/*`, `tests/test_m54_leaks.py`, `tests/host/leaks_host.c` | Original; behavior after FujiMod's LIGHT LEAKS documentation (read only, no code) | M54 |
| Native LIGHT LEAKS: values 8-10 in `mod/x100t_fx_settings.*`, `mod/x100t_still_entry.S`, `mod/x100t_fx_recipes.c`, `mod/x100t_still_effects.c`; the page in `src/x100t_dev/fx_menu.py`; `src/x100t_dev/recipe_editor.py`, `custom_run.py`, `memory_layout.py`; icon `adapted/x100t/icons/light-leaks.gvff`; `reports/m55_tools/*`, `tests/test_m55_leaks.py` | Original; settings and recipe keys after FujiMod's documentation and schema (read only) | M55 |
| Native FILM BORDERS: `mod/x100t_film_borders.*` (engine, own 5x7 font), the stage and `saved_window` in `mod/x100t_still_effects.c`, values 11-12 and six pages in `mod/x100t_fx_settings.*`, `mod/x100t_still_entry.S`, `mod/x100t_fx_recipes.c`; CREATIVE EFFECTS in `src/x100t_dev/fx_menu.py`; `still_effects.py`, `custom_run.py`, `recipe_editor.py`, `memory_layout.py`; icon `film-borders.gvff`; `reports/m56_tools/*`, `tests/test_m56_borders.py`, `tests/host/borders_host.c` | Original; styles, proportions and recipe keys after FujiMod's documentation (read only) | M56 |

| Settings format 3 and migration in `mod/x100t_fx_settings.*`, the setting table in `mod/x100t_still_entry.S`; native DATE STAMP `mod/x100t_date_stamp.*` (procedural seven-segment digits) and its stage in `mod/x100t_still_effects.c`; `.state_bss` in `src/x100t_dev/memory_layout.py`, `still_effects.py`; `custom_run.py`, `recipe_editor.py`; icon `date-stamp.gvff`; `reports/m57_tools/*`, `tests/test_m57_settings.py`, `tests/test_m57_stamp.py`, `tests/host/settings_host.c`, `tests/host/stamp_host.c` | Original; DATE STAMP rows and recipe keys after FujiMod's documentation and schema (read only, no code, font or art) | M57 |
| Native NEGATIVE: original model `src/x100t_dev/negative_model.py`, fixed point `mod/x100t_negative.*` and its generated table, value 17 in `mod/x100t_fx_settings.*`, `mod/x100t_still_entry.S`, `mod/x100t_fx_recipes.c`, its stage, the holes and clear-base rebate in `mod/x100t_still_effects.c`, `mod/x100t_film_borders.c`; the RAW+JPEG once-per-capture window restarted at the preview pass's end; native ULTRAFINE and ULTRAFINE+RAW: the quantizer hook and IMAGE QUALITY entry in `mod/x100t_still_effects.c`, `mod/x100t_still_entry.S`, the global mode in `mod/x100t_fx_settings.*`, value rows and choices in `src/x100t_dev/fx_menu.py`, install in `still_effects.py`; `reports/m58_tools/*`, `tests/test_m58_negative.py`, `tests/test_m58_quality.py` | Original; NEGATIVE and ULTRAFINE behavior after FujiMod's manual and film-borders and jpeg-max READMEs (read only, no code, curve or table); Taylor's once-per-capture rule kept, its window's start moved | M58 |
| M59: `BURSTn` drive token in `src/x100t_dev/still_effects.py`; `reports/m59_tools/*`; `tests/test_m59_qualification.py`; the opt-in experimental tree `m59-experimental/` (public FujiMod `98e18fef`, GPL-2.0, unmodified apart from its recorded build adapters and three experimental X100T catalog adapters, outside the workspace) | Original tooling; upstream emulator built from public source, not redistributed | M59 |
| M60: `--card-budget` and `rebind_card_budget` in `src/x100t_dev/still_effects.py`; `reports/m60_tools/*`; `tests/test_m60_card_budget.py`; the opt-in M60 experimental tree `m59-experimental/m60/` (public FujiMod `98e18fef` with eleven recorded local corrections, `PATCH_LEDGER.md`; GPL-2.0; outside the workspace; not committed or sent upstream) | Original tooling; upstream emulator built and corrected locally from public source, not redistributed | M60 |
| M61: `reports/m61_tools/*` (ledger generator, post-regression, end record); X100T stock keyboard map (`X100T_M61_NATIVE_KEYBOARD.md`) from X100T 1.11 code and native runs; Jake's X70 `lib/text-entry` read as a structural reference only (local use); public FujiMod `main` `b317664a` fetched into the isolated `m59-experimental/m60-ref` clone only. No upstream code copied | Original tooling and research; no source from a private upstream change, a private upstream change or a private upstream change (permission unknown, not available) | M61 |
| M62: `reports/m62_tools/*` (calibration mapping and witness probes, maker-note reader, keyboard caller and site scans, monochrome register scan, ledger generator, post-regression, end record); experimental P12 (`m59-experimental/m60/m62-p12.patch`: catalog `cfgdata_location` from the catalog's own `card-files.generated.json`, plus three Rust tests) and `m60/qual/stock62.py`, `controls62.py`. No upstream code copied | Original tooling and research; P12 is a local correction to public FujiMod (GPL-2.0) in the isolated experimental tree only; no source from a private upstream change, a private upstream change or a private upstream change (permission unknown, not available) | M62 |
| M63: `reports/m63_tools/*` (approved install-plan recorder, conversion-slot scan, JPEG measurement, ledger, post-regression, end record); `experimental/m63_loader/` (loader, opt-in runner, 9 tests): original; it replays the approved installer's own recorded writes and loads the approved runtime correction file unchanged. No upstream code copied | Original tooling; runs against public FujiMod (GPL-2.0) experimental build 4; FujiMod manual read for control names only | M63 |
| M64: native MONOCHROMATIC COLOR: `mod/x100t_mono_color.c`, `.h` is an adaptation of Taylor Chapman's (heytchap) `lib/tone-effects/tone_fx.c` (the private upstream repository origin/main `<private rev>`, blob `b3b20be3`, first added in `<private rev>`), merged FujiMod work adapted locally under the permission Bryce relayed from Taylor and Jake: only its MONOCHROMATIC COLOR stage (step constants WC_B, WC_R, MG_B, MG_R, the midtone bell, the 16-luma taper and the offset rounding, unchanged); HIGHLIGHT ROLLOFF, SPLIT TONING and VIGNETTE not used. Host comparison `tests/host/mono_host.c` compiles upstream `tone_fx.c` and `x70_tone_fx.h` (blob `e809bc28`) by `git cat-file` from Jake's checkout into the ignored `reports/mono-host/upstream`, never into our sources. X100T integration: values 18-19 at settings 0x3fe-0x3ff in `mod/x100t_fx_settings.*`, the stage in `mod/x100t_still_effects.c`, the `monochromatic_color` recipe key (upstream's tone_text grammar, restricted to WC and MG, re-implemented) in `mod/x100t_fx_recipes.c` and `src/x100t_dev/recipe_editor.py`, the page in `src/x100t_dev/fx_menu.py`, `custom_run.py`, icon `adapted/x100t/icons/mono_color_icon.py` (original), `reports/m64_tools/*`, `tests/test_m64_mono_color.py` | Taylor Chapman's tone effects, adapted locally, not redistributed; integration by Bryce Joles | M64 |
| M65: `reports/m65_tools/*` (RAW matrix, availability, capacity and fault checks, memory accounting, inventory and ledger, post-regression, end record); `experimental/m63_loader/run.py` steps FIND, ARM, PRESS, RELEASE and `--card-json`; RAW CONVERSION films (`x100t_raw_commit`, `x100t_raw_key`, `x100t_raw_tag` and four entries), MONOCHROMATIC COLOR availability (`x100t_fx_row_disabled`), the 128-ID span, 16 page slots, 64 row icons and the development-only capacity build; `tests/test_m65_*.py`, `tests/host/raw_host.c`: original, from our own traces. No new adaptation; Ties' a private upstream change not used | Bryce Joles | M65 |
| M66: `reports/m66_tools/*` (baseline, .bss recount, card-film, SETTING CONTROL, conversion-effect and WB SHIFT runs and checks, memory accounting, inventory and ledger, post-regression, end record); `experimental/m63_loader/run.py` `--card-file`; card films in RAW CONVERSION (`raw_card`, card rows, AS SHOT by slot), the RAW CONVERSION still pass (`x100t_fx_conversion_developing`, the converting branch of `x100t_fx_begin`), SETTING CONTROL (`policies`, `publish_owned`, `store_owned`, `serialize_titled`); `tests/test_m66_*.py`; static traces of 0x107df0c and the 0xe2 sites: original, from our own traces and FujiMod's public manual (read for names and behavior only). Taylor Chapman's engines run unmodified on the conversion plane. No new adaptation; Ties' a private upstream change and a private upstream change not used | Original work; no upstream source used | M66 |
| M67: `reports/m67_tools/*` (geometry, conversion-effect matrix, card identity, active recipe runs and checks, hunks, memory accounting, inventory and ledger, experimental copy); `experimental/m63_loader/run.py` `--save-on-supply-off`; the active recipe, UNSELECT RECIPE and COMPARE WITH CURRENT (`active_set`, `unselect_prepare`, `compare_prepare`, `x100t_fx_select`); `tests/test_m67_active_recipe.py`; static checks of the brief's aspect addresses: original, from our own traces and FujiMod's public manual (read for names and behavior only). No new adaptation; fujimod a private upstream change already equivalent in the experimental tree; Ties' a private upstream change and a private upstream change not used | Original work; no upstream source used | M67 |
| M68: `reports/m68_tools/*` (baseline, completion traces, corrected conversion runs, scene measurement, shot-versus-conversion, exposure and stock-control runs, experimental copy, inventory and ledger); `experimental/m63_loader/run.py` steps `WAITW`, `UNTILJPG`, `TRACE` (read only); the diagnostic-only lease survey in `mod/x100t_still_effects.c` under `X100T_DIAGNOSTIC_LEASE` (not in the default build); the scene RAF of our own approved-emulator run `m52-c-raw-l32` used unmodified as input. FujiMod's public a private upstream change, `63edf401` and a private upstream change were read for offsets and names only; none was adapted | Original work; no upstream source used | M68 |
| M69: `reports/m69_tools/*` (history and copy search, still scene, inventory and ledger, experimental copy, post-regression, snapshot end record); `src/x100t_dev/seal_snapshot.py` and `tests/test_m69_seal_snapshot.py`; `experimental/m63_loader/run.py` steps `DEV`, `GPIO` and the option `--sensor-scene` (host input to the emulator's own `sensor_rgb`, `gpio_input` and `device_state_values`). FujiMod's `date-folders` mod (the private upstream repository `date-folders` (private source)) was read for its hook contract only; nothing was adapted. No upstream source was copied | Original work; no upstream source used | M69 |

| M70: `reports/m70_tools/*` (scenes, run groups, measurement, still-engine words, shutter, DRAM-dump trace, ARM listing, inventory and ledger, experimental copy, post-regression, snapshot end record); `experimental/m63_loader/run.py` step `DUMP` (read-only guest memory). FujiMod's `noise-reduction` mod documentation (the private upstream repository `noise-reduction/README.md` (private source), `DESIGN.md`) and the private upstream repository `research/film-simulation/emulator-stage.md`, `recipe-engine.md` were read for register contracts only; nothing was adapted or copied | Original work; no upstream source used | M70 |
| M71: `reports/m71_tools/*` (run groups, xrefs, register groups, gain grid, function matcher, memory, capability matrix and blocker database, inventory and ledger, experimental copy, post-regression, snapshot end record with the seal-input guard); `experimental/m63_loader/run.py` steps `BW`/`BWE` (read-only bus transaction watch). the private upstream repository was read only: `firmware/mapped/x70-110.elf` bytes for signature matching, `decomp/app/symbols/*.txt` names, the firmware registry, and `aspect-ratio` (private source), `noise-reduction` (private source) as reference; nothing was adapted or copied. The emulator's `still.rs`/`film.rs` were read, not modified | Original work; no upstream source used | M71 |
| M72: `mod/x100t_tone.c` (half-step HIGHLIGHT/SHADOW TONE: stock blend rule at t=64 between adjacent grid entries, bilinear, anchor rule, RAW development suspension), `tests/host/tone_host.c`, the half-step pickers in `src/x100t_dev/fx_menu.py` (`tone_choices`), the recipe tone parser/writer in `mod/x100t_fx_recipes.c`, `recipe_editor.py` half-step acceptance; `reports/m72_tools/*` (run groups, bus diff, half-step definition, measurement, betweenness, maker note, first divergence, grid search, inventory, capability, ledger, experimental copy, post-regression, end record). The grid, lookup and blend are stock X100T 1.11 firmware facts used in place (not copied). the private upstream repository was read only: the X70 1.10 ELF for the grid search and the Ghidra corpus (`tools/arm_corpus.py`) for the X70 lookup and blend, as reference; nothing was adapted or copied. FujiMod's half-step definition was not used (not known) | Original work; no upstream source used | M72 |
| M73: `x100t_fx_action_value` in `mod/x100t_fx_recipes.c` and its call in `x100t_translate_entry` (`mod/x100t_still_entry.S`): RECIPES opens on the active recipe; `reports/m73_tools/*` (run groups, key map, key consumers, measurement, maker note, matcher run, inventory, capability, ledger, experimental copy, post-regression, end record). FujiMod's recipe README was read for the behavior ("Opening RECIPES selects the loaded recipe"); its code was not read or copied. the private upstream repository's noise-reduction README and Ghidra corpus were read only, as reference | Independent implementation of documented behavior; no upstream source used | M73 |
| M74: `experimental/m63_loader/run.py` (scene and control re-assertion after `PO`, opt-in `--face-results empty`); `reports/m74_tools/*` (RAF dissector, run groups, frame and persistence evidence, inventory, capability, ledger, experimental copy, post-regression, end record). No mod source changed. The emulator's face-detector model (experimental fork, X-E2S latency) and Taylor Chapman's burst rule in `mod/x100t_still_effects.c` were read only; no upstream source copied | Harness corrections and independent tools; no upstream source used | M74 |
| M75: `mod/x100t_shape.c`, `mod/x100t_shape.h` (new); `mod/x100t_still_entry.S` (IMAGE SIZE size, aspect and footer entries; translate and row-state additions); `mod/x100t_fx_settings.c/.h` (aspect word); `src/x100t_dev/still_effects.py` (SHAPE_SITES, footer branch), `src/x100t_dev/fx_menu.py` (`size_choices`); `tests/host/settings_host.c` (one stub); `reports/m75_tools/*`. Written for the X100T from its own encoder call sites. the private upstream repository's aspect-ratio, framing-guideline, surround-view and desqueeze mods and the X100F panoramic project were read as architectural reference only; no upstream source copied. Taylor Chapman's sources unchanged | Original X100T implementation; reference only | M75 |
| M76: `mod/x100t_text_entry.c`, `mod/x100t_text_entry.h` (new: text-entry engine); `mod/x100t_fx_recipes.c` (RENAME RECIPE: name cache, `fx_rename_request`, `rename_serialize` inside the M64 UPDATE transaction, text page publishing); `mod/x100t_fx_settings.c` (text hooks, slot rows 0x40c-0x411); `mod/x100t_shape.c/.h` (17:6, 2.35:1, 7:6); `src/x100t_dev/fx_menu.py` (`text_entry_page`, `size_q_choices`, six ratios), `src/x100t_dev/still_effects.py` (`-Oz` for the four size-optimized sources, `text_plan`), `src/x100t_dev/memory_layout.py` (block 0x1a00); `tests/host/settings_host.c`, `tests/host/parser_host.c` (stubs); `reports/m76_tools/*`. Written for the X100T on its own menu framework: the stock keyboard (0x107c714) was not reused, no upstream source was copied, and no protected Taylor file changed. |
| M77: `mod/x100t_text_entry.c/.h` (NAME RECIPE: NEW RECIPE row, `TEXT_SAVES`, duplicate refusal -64, `fx_text_saved`); `mod/x100t_fx_recipes.c` (`fx_save_named_request`, `fx_name_taken`, `save_name`, named `serialize_titled` save, SAVE numbering through `next_number`); `src/x100t_dev/fx_menu.py` (NAME RECIPE page, NEW RECIPE record); `src/x100t_dev/seal_snapshot.py` (structural output isolation); `experimental/m63_loader/{loader,run}.py` (build table, `EYE:`, `--access-point`); `tests/host/parser_host.c` (stub); `reports/m77_tools/*`. Written for the X100T; no upstream source was copied into the mod, and no protected Taylor file changed. FujiMod main is used unmodified apart from P12 as opt-in experimental build 5. |
| M79: `mod/x100t_fx_settings.h/.c` (VIGNETTE becomes effect value `FX_VIGNETTE` 22 with limit 4 and setting 0x412; M78's separate global load removed); `mod/x100t_fx_recipes.c` (`tone_effects` key with upstream's four vignette texts, partial on other texts, COMPARE item 21, `struct fx_recipe` 54 B); `mod/x100t_still_effects.c` (reads `values[FX_VIGNETTE]`); `src/x100t_dev/fx_menu.py` (`VIGNETTE_ROW`, last row of CREATIVE EFFECTS), `src/x100t_dev/still_effects.py` (`RECIPE_BYTES` 54), `src/x100t_dev/custom_run.py` (`vignette()`); `experimental/m63_loader/loader.py` (build 9 = FujiMod main 406f443d unmodified, opt-in), `experimental/m63_loader/run.py` (`modeled_supply_off`, bounded TRACE slices on boards with a modeled supply); `tests/test_m79_vignette_native.py` and M79 corrections in twelve earlier test files; `reports/m79_tools/*`. The engine is the unchanged M78 copy of Taylor Chapman's tone-effects with a private upstream change VIGNETTE (equal to the private upstream repository `ddfb2252`, dithered). Recipe texts follow FujiMod's `tone_text.c`; no FujiMod source was copied into the mod. No protected Taylor file changed. Provenance: X100T_M79_UPSTREAM_RECONCILIATION.md §3 (M78's is in X100T_M78_SOURCE_PROVENANCE.md). |
| M80: `mod/x100t_playback.c` (new; adapted from a private upstream change `lib/shaped-capture/playback.c` at `4edb3aab`, Christopher Rudmin: size identity for added sizes, shared-edge base, 16x8 RESIZE rounding; rewritten for X100T overlay 4b sites and sizes); `src/x100t_dev/still_effects.py` (`PLAYBACK_SITES`, `PLAYBACK_LINKS`, opt-in `X100T_PLAYBACK=1`; read-only `HEAP` drive key); `experimental/m80_supervisor/supervise.py` and `test_supervise.py` (new: isolated child, external watchdog, AUTO POWER OFF manifest); `tests/test_m80_playback.py`, `tests/host/playback_host.c` (new); `reports/m80_tools/*`. No upstream code was copied byte for byte; provenance in the file header and X100T_M80_UPSTREAM_RECONCILIATION.md. No protected file changed. |
| M81: `mod/x100t_playback.c` (encoder size index hook `x100t_playback_encode_index`, exact 18-size table replacing M80's shared-edge acceptance); `mod/x100t_raf_geometry.c` (new; the in-place RAFData rewrite idea from a private upstream change `aspect-ratio/raf.c` (private source) at `4edb3aab`, Christopher Rudmin, rewritten for the X100T layout, hook and guards); `mod/x100t_shape.c/.h` (`x100t_shape_current`); `adapted/upstream-m81/smooth-skin/` (new; a private upstream change `lib/smooth-skin` at `d41ebb72`, Christopher Rudmin, copied byte for byte); `mod/x100t_still_effects.c` (`smooth_skin()` and `PIPELINE()` behind their defines); `mod/x100t_fx_memory.c` (lease high-water mark behind `X100T_PIPELINE_MEMORY`); `src/x100t_dev/still_effects.py` (`ENCODE_SIZE_INDEX`, `RAF_SITES`, `X100T_RAF_GEOMETRY`, `X100T_SMOOTH_SKIN_LEVEL`); `experimental/m63_loader/loader.py` (build 10), `run.py` (power check); build 10 = FujiMod `406f443d` + `m81-b22.patch` (original); `tests/test_m81_*.py`, `tests/host/raf_host.c` (new); `reports/m81_tools/*`. Taylor's engines unchanged. |
| M82: `mod/x100t_fx_settings.h/.c` (SMOOTH SKIN becomes effect value `FX_SMOOTH_SKIN` 23 with limit 3 and setting 0x413; `X100T_ARM_ENTRY` on the 13 functions stock calls); `mod/x100t_fx_recipes.c` (`smooth_skin` key with FujiMod's off/weak/strong texts from a private upstream change `c7d37600`, COMPARE item 22); `mod/x100t_still_effects.c` (reads `values[FX_SMOOTH_SKIN]`, status 6 and no lease in RAW CONVERSION); `src/x100t_dev/still_effects.py` (opt-in `X100T_THUMB`, `ArmSymbols`, `arm_call_targets`); `src/x100t_dev/fx_menu.py`, `custom_run.py` (SKIN row); `reports/m82_tools/*`. The SMOOTH SKIN engine (Christopher Rudmin, a private upstream change `d41ebb72`) stays unchanged. a private upstream change's setter table was used as a reference only. | X100T | written for the X100T; engine and recipe vocabulary credited to Christopher Rudmin and FujiMod |
| M83: `mod/x100t_fx_recipes.c` (B-26: `tone_list` reads FujiMod's comma-separated `tone_effects`; partial recipes are listed and applied (`LIB_PARTIAL`); SAVE CURRENT and UPDATE write what this body expresses, DUPLICATE and RENAME keep the text); `src/x100t_dev/still_effects.py` (`KERNEL_STATUS_WRITES`: for Thumb images only, the four EXR II exception-return words `msr spsr_cf` become `msr spsr_cxsf`, adapted from a private upstream change `9fc62d7a`, Christopher Rudmin; each stock word checked first); `src/x100t_dev/write_guard.py` and `shims/sitecustomize.py` (new: sealed evidence is read only); `reports/m83_tools/*` (new); tests `test_m83_*.py` (new) and M83 corrections in `test_m38_gates`, `test_m77_naming_and_builds`, `test_m79_vignette_native`. a private upstream change (Christopher Rudmin) was read as a reference only. Taylor's engines, the VIGNETTE and SMOOTH SKIN engine copies and the film tables are unchanged. | X100T | written for the X100T; the kernel correction credited to Christopher Rudmin (a private upstream change) and the recipe vocabulary to FujiMod |
| M84: `src/x100t_dev/still_effects.py` (defaults: playback hooks on, Thumb-2 for the four SIZE_OPTIMIZED files; opt-in `X100T_FRAMING` sites and source); `mod/x100t_framing.c`, `tests/host/framing_host.c`, `tests/test_m84_framing.py` (new); `tests/test_m80_playback.py` (annotated default correction); `reports/m84_tools/*` (baseline, upstream fetch, plans and build matrix, default configurations, playback jobs and measurement, interworking audit and regression scripts copied from M83, framing and stack runs, bracket trace, run summaries, publisher, end record). Upstream (read only): a private upstream change, a private upstream change and a private upstream change used as reference for framing and playback; a private upstream change and a private upstream change as reference for the stack and scheduling measurements; nothing copied. |

| M85: `mod/x100t_framing.c` (rewritten: composer hook at BL 0x13117a0, margins for six added ratios) and `src/x100t_dev/still_effects.py` (`FRAMING_SITES` moved; opt-in unchanged); `tests/host/framing_host.c`; `tests/test_m85_framing.py`, `tests/test_m85_blocker_database.py`, `tests/test_m85_film_roll_model.py` (new); `tests/test_m84_framing.py` (reduced, annotated); `tests/test_m77_naming_and_builds.py`, `tests/test_m78_standing.py`, `tests/test_m83_evidence.py` (28 records); `experimental/m63_loader/loader.py`, `run.py`, `test_loader.py` (build 11, `--data-cache-timing`); `reports/m85_tools/*`; blocker register regenerated. Upstream: openfugaku-tools 20f74bcc built offline as experimental build 11 (emulator only, with the local B-22 patch); a private upstream change read as reference only; nothing copied into the mod. |
| M86: `mod/x100t_playback_film.c`, `mod/x100t_custom_bracket.c` and `_fields.h` (new); `mod/x100t_still_effects.c` and `src/x100t_dev/still_effects.py` (per-photo film, new defaults, switches); `experimental/m63_loader/*` (build 12, virtual phone); `reports/m86_tools/*`; `tests/test_m86_*.py` (new) and eight annotated tests (one in `experimental/`); blocker register (29 records). Upstream: openfugaku-tools a private upstream change and a private upstream change (chris-rudmin) are in local experimental build 12 (emulator only). The per-photo record follows the idea of a private upstream change and the phone client is adapted from a private upstream change (both Chris Rudmin); the memory-reader audit follows a private upstream change. a private upstream change (Jake Teton-Landis's design, X100T port by itsties) and a private upstream change were read as reference for the bracket; no code was copied. The full list is in X100T_M86_UPSTREAM_DELTA.md. |
| M87: `mod/x100t_custom_bracket.c`, `mod/x100t_film_roll.c`, `mod/x100t_shooting.c` and `.h`, `src/x100t_dev/shooting_menu.py`, `fx_value_extents.json` (new or rewritten); `mod/x100t_playback.c` (phone copy sizes), `x100t_framing.c`, `x100t_fx_recipes.c`, `x100t_fx_settings.c`, `x100t_text_entry.c`, `x100t_still_effects.c`, `src/x100t_dev/still_effects.py`, `fx_menu.py` (changed); `reports/m87_tools/*`; `tests/test_m87_*.py` (new) and annotated tests; blocker register (31 records). Upstream: the bracket follows Jake Teton-Landis's custom-settings-bkt, whose X100T port is by itsties (a private upstream change); the live-grid calls and the solid-block resource are findings of `lib/framing` (Jake Teton-Landis; X100T hooks by itsties, a private upstream change); two test ideas are from a private upstream change (Chris Rudmin). No code was copied. Taylor Chapman's engine files are unchanged. The full list is in X100T_M87_UPSTREAM_DELTA.md. |
