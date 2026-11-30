# X100T milestone 25: FujiMod feature tracker (Gate 5)

*X100T research and development by Bryce Joles. Checklist text by the FujiMod project (fujimod.com / justjake/fujimod), preserved verbatim.*

2026-11-16. Database: `reports/m25-prov/fujimod_tracker_m25.json`. Builder: `reports/m25_tools/build_tracker_m25.py`. **No camera.**

## Structure

- **Both original snapshots, verbatim and unedited:** `legacy-x70-71` (the user-requested checklist) and `current-upstream-115-2026-11-12` (fetched from fujimod.com). M25 re-confirmed from verbatim page text that the X100T block is unchanged.
- **One enriched record per original item (186):** stable id, original wording, source snapshot, category, normalized feature, X100T applicability, dependencies, implementation type, existing X100T evidence, emulator tests, physical dependency, **status**, **tractability**, acceptance criteria, last verified date, and any status change with its reason.
- **Two independent dimensions.** *Status* records evidence: VERIFIED_OFFLINE, EMULATOR_ONLY, NOT_IMPLEMENTED, UNKNOWN, BLOCKED_PHYSICAL or N/A. *Tractability* records offline difficulty: EMULATOR_ONLY_CANDIDATE, PARTIAL_OFFLINE, HARDWARE_BLOCKED, UNASSESSED, and so on. An easy feature is not an implemented one.
- **Crosswalk** by exact source text from every legacy item to the matching current items. Normalized features: 28 legacy, 56 current, 26 shared, 2 legacy-only (`af`, `af-scene-capture`), 30 current-only. Checklist items and normalized features are counted separately.

## Status counts before → after M25

| Snapshot | VERIFIED_OFFLINE | EMULATOR_ONLY | NOT_IMPLEMENTED | UNKNOWN | BLOCKED_PHYSICAL | N/A |
|---|---|---|---|---|---|---|
| legacy-71 before | 0 | 3 | 24 | 24 | 19 | 1 |
| legacy-71 after | **3** | **10** | 24 | 14 | 19 | 1 |
| current-115 before | 0 | 3 | 59 | 33 | 20 | 0 |
| current-115 after | **3** | **10** | 59 | 23 | 20 | 0 |

## The 10 changes (each applied to both snapshots; 20 records)

| Item | New status | Evidence |
|---|---|---|
| Update file registered, unpacked and its corpus exported | VERIFIED_OFFLINE | firmware hash verified; all 11 units match upstream unit hashes; corpus exported earlier |
| Service-mode entry, debug gate and FF80 memory access located | VERIFIED_OFFLINE | located statically in M13/M14; never invoked |
| Settings layout located | VERIFIED_OFFLINE | native setting IDs, C1–C7 and code tables located and exercised (`test_custom_settings`, `test_native_menus`) |
| Boot | EMULATOR_ONLY | `test_real_rec`, `test_leads_and_emulator` |
| Record picture | EMULATOR_ONLY | `test_capture` |
| Control input | EMULATOR_ONLY | `test_native_menus`, `test_custom_settings` |
| Menus | EMULATOR_ONLY | `test_native_menus`, `test_nested_menus` |
| Film simulations | EMULATOR_ONLY | `test_card_and_sweep`, `test_film_menu` |
| Playback picture | EMULATOR_ONLY | `test_playback` |
| SD | EMULATOR_ONLY | `test_card_and_sweep` |

These statuses describe **our** X100T emulator and offline evidence. They are not upstream statuses (fujimod.com still shows the X100T at 6/15 static and 4/18 emulator) and not camera evidence.

## Features (56 current)

**Status:** 3 EMULATOR_ONLY (film-sims, card-films, recipes), 53 NOT_IMPLEMENTED, 0 VERIFIED_OFFLINE. Unchanged.

**Tractability:** 10 EMULATOR_ONLY_CANDIDATE, 26 PARTIAL_OFFLINE, 15 HARDWARE_BLOCKED, 5 UNASSESSED.

- `recipes` gains supporting evidence from the M25 host recipe editor, whose output the real card parser accepts. Its status stays EMULATOR_ONLY.
- `film-editor` stays **NOT_IMPLEMENTED**. The host recipe editor is project tooling, not the on-camera FujiMod Film Editor.

## Rules enforced by tests

`tests/test_m25_analysis.py`:
- the snapshots in the database equal the M22 sources byte for byte;
- there are 71 and 115 items;
- the crosswalk numbers are 28 / 56 / 26 / 2 / 30;
- every change has a reason and names tests;
- no feature is VERIFIED_OFFLINE;
- every camera and SD item is BLOCKED_PHYSICAL.

## Highest-value next offline features

Ranked by user value, reuse, testability and risk:
1. Recipe workflow: wire the host editor into an emulator recall run.
2. `recipe-exif`.
3. `hide-films`.
4. `menu-order`.
5. `date-folders` and `sd-volume-name`.
6. A Film Editor menu-reachability study.
