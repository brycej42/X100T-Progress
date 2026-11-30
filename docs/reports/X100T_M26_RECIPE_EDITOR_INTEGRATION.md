# X100T milestone 26: recipe editor end-to-end (Gate 4)

*X100T research and development by Bryce Joles. Builds on FujiMod by Jake Teton-Landis.*

2026-11-16. **Emulator evidence only. No camera, no card, no firmware change.**

| Item | Location |
|---|---|
| Editor | `src/x100t_dev/recipe_editor.py` (M25, extended) |
| Batch | `reports/m26_tools/recipe_recall_batch.py` |
| Card specs | `reports/m26-prov/recipe-recall/editor-{singles,mixed,iso}.json` |
| Runs | `reports/custom-run/m26-ed-*` |
| Tests | `tests/test_m26_recipe_recall.py` (replay tier); editor unit tests in `tests/test_m25_recipe_editor.py` and `tests/test_m26_analysis.py` |

## Pipeline

1. The host editor builds recipes and slot assignments (`CardLayout.save`).
2. `CardLayout.card_spec()` exports the exact card files (`FUJIMOD/SETTINGS.JSN`, `FUJIMOD/RECIPES/*.JSN`).
3. The existing `custom_run` harness boots `reports/custom-run/build7` in the Rust emulator with that virtual card.
4. Native keys recall slot C*k*. Scrolling to slot *k* also recalls the slots above it, so a run's final state is slot *k*'s recall.
5. The mod's state is read back: `store.recipe_status`, `store.recipes` (what the mod parsed), `store.iso.result` (recall transaction), and `store.readback` (stock settings).

Each run is a fresh boot (17 runs: 7 + 4 + 5, plus one no-shot rerun).

## Results

**Layout 1, editor-singles (C1–C7).** These are the same values as the hand-written `reports/native-recipes/singles.json`.

- All 7 recipes are assigned and loaded, and 0 are refused.
- Each slot's readback equals the earlier hand-written-file run `tone-key{k}` on every shared field: film, film_set, color, sharpness, highlight, shadow, nr, dr, wb. The reference runs predate the kelvin and WB-shift readback fields.
- There are no rollbacks, and at least 6 distinct end states.

**Layout 2, editor-mixed (C1–C4, no ISO).**

- The mod parsed the editor's films exactly (13, 12, 7, 1) and DR exactly (3, 2, 1, 3).
- At the default live ISO, stock's menu rule disables DR200 and DR400, so slots 1, 2 and 4 were **refused and rolled back**:
  - accepted = 0, and `rolled_back` reaches 3 by slot 4;
  - each readback is the stock slot's own film (3, 20, 14 = `custom_run.SLOTS`), with dr 1.
- Slot 3 (Monochrome, DR100) applied: film 7, dr 1.

The first test oracle expected film and DR to apply here. It was wrong, and investigating it produced this finding instead of a pass. The finding agrees with `test_dynamic_range_follows_stock_menu_rule` from earlier milestones.

**Layout 3, editor-iso (C1–C5, with ISO).**

| Slot | Recipe | Readback | Transaction |
|---|---|---|---|
| 1 | Classic Chrome, DR400, ISO 800 | film 13, dr 3 | complete |
| 2 | Pro Neg. Hi, DR200, ISO 400 | film 12, dr 2 | complete |
| 3 | Astia, DR400, ISO 1600 | film 1, dr 3 | complete |
| 4 | Velvia, DR200, ISO 3200 | film 3, dr 2 | complete (run `-noshot`) |
| 5 | Monochrome, DR400, ISO 500 | stock slot film 11, dr 1 | **refused**, rolled back |

The shot run `m26-ed-iso4` completed the recall and then stopped at the unmodeled register `0xfff30004` (PC `0x938064`). This is the documented limitation for shots at ISO 2500 and above (`CLAUDE_HANDOFF.md`). The run is kept and pinned by `test_iso3200_shot_hits_the_known_unmodeled_register`. The recall was repeated with `--shots 0`. **The register was not modeled or stubbed.**

## Editor change from this finding

`Recipe.stock_rule_warnings()` flags recipes that are valid files but that stock may refuse at recall:

- DR200 without ISO 400 or higher;
- DR400 without ISO 800 or higher;
- either DR with a missing ISO.

The thresholds are the lowest ISO each DR was observed to apply at in emulator records:

- k-r5 (DR200 at ISO 400) and k-r6 (DR400 at ISO 800) applied;
- k-r7 (DR400 at ISO 500), x-low6 and x-low7 were refused.

DR200 at ISO 250 or 320 has no record, so the warning there is conservative. Warnings never make a recipe invalid, and the mod's refusal is transactional, so the outcome is safe either way. Covered by `test_editor_warns_where_stock_refuses_dr` (12 cases).

## Test counts

Counted from `pytest --collect-only` test IDs.

**Valid recipes accepted: 21.**

- 9 editor/parser tests:
  - `test_editor_output_loads_in_real_parser` ×3;
  - every native film loads (12 films in one test);
  - save/reload round trip;
  - slot isolation;
  - assignment file accepted by the real parser;
  - capabilities labels;
  - exposure compensation flagged but accepted.
- 12 emulator recalls that applied: singles 1–7, iso 1–4 and mixed 3.

**Invalid or refused: 23.**

- 19 editor/parser refusals:
  - `test_invalid_edit_refused_by_editor_and_parser` ×13 (highlight, shadow, iso, WB red, WB blue, film, DR, WB, grain, halation color, exposure compensation, name, unknown key);
  - non-integer tone;
  - wrong kelvin step;
  - native-only refuses mod film and effects;
  - stricter kelvin pairing;
  - a refused save writes nothing;
  - writes stay inside the root.
- 4 emulator recalls refused by stock's menu rule and rolled back: mixed 1, 2 and 4, and iso 5.

**Other tests:**

- 12 stock-rule warning cases;
- 3 table-parity tests against the parser source;
- 1 spec-equality test;
- 1 rollback-count test;
- 2 non-vacuity tests;
- 1 known-limitation test.

`test_m26_recipe_recall.py` collects 20 tests.

## Bounded claims

- Editor-written files load, recall and apply through the X100T 1.11 mod **in the emulator**, and refusals roll back exactly.
- This says nothing about a physical camera, real SD card timing, or the ISO ≥ 2500 shot path.
- The tracker status for `recipes` stays **EMULATOR_ONLY**.
