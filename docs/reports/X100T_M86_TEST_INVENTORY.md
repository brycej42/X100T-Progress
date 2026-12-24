# X100T M86 — The ten tests removed between M84 and M85

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-20. Host-only audit. Tools: `reports/m86_tools/regression_inventory.py`, `reports/m86_tools/removed_tests.json`,
`tests/test_m86_regression_audit.py`.

## 1. Inventories

M84's and M85's node lists were rebuilt from the seals. Each milestone's tests were collected under that milestone's own
guard from the files sealed in `records/m84-end` and `records/m85-end`. Where a sealed test reads DEV at import
(`test_m77_naming_and_builds.py`), its test names and decorators were compared by AST with the later seal instead.

| Inventory | Nodes | File |
|---|---:|---|
| M84 (sealed) | 3,699 | `reports/m86-prov/inventory/m84-nodes.txt` |
| M85 (sealed) | 3,752 | `m85-nodes.txt` |
| M86 start | 3,801 | `m86-start-nodes.txt` |

M84 → M85: **10 removed, 63 added** (`compare-m84-m85.json`). All 10 removed nodes are in `tests/test_m84_framing.py`.
The 63 added are `test_m85_blocker_database.py` (23), `test_m85_film_roll_model.py` (27) and `test_m85_framing.py`
(13). The M86 final inventory and its comparison with M85 are in X100T_M86_FINAL_REGRESSION.md.

## 2. The ten nodes

M85 moved framing from M84's eight calls of the geometry routine to one composer call (0x13117a0). The M84 tests of
the old site went with it.

| Removed node (test_m84_framing.py) | Asserted | Disposition | Replacement (test_m85_framing.py) |
|---|---|---|---|
| test_framing_sites_are_the_eight_stock_calls_of_the_geometry_routine | the eight BL sites | retired (site no longer used) | test_the_framing_site_is_the_composer_call |
| test_an_added_ratio_narrows_only_the_three_two_clips[17:6] | only 3:2 clips narrowed | renamed | test_an_added_ratio_frames_only_the_three_two_entries[17:6] |
| … [2.35:1] | same | renamed | …[2.35:1] |
| … [4:3] | same | renamed | …[4:3] |
| … [5:4] | same | renamed | …[5:4] |
| … [65:24] | same | renamed | …[65:24] |
| … [7:6] | same | renamed | …[7:6] |
| test_lcd_and_finder_windows | LCD and EVF window values | consolidated | the parametrized test above plus test_rounding_reproduces_stock_margins |
| test_no_ratio_leaves_every_clip_stock | no ratio, no change | renamed | test_no_ratio_leaves_every_layer_stock |
| test_the_window_has_the_saved_jpeg_shape | window aspect = JPEG aspect | renamed (bound 1 % → 0.6 %) | test_the_window_has_the_saved_jpeg_shape |

No removal was accidental. **No coverage was lost:** each assertion has a replacement that checks the same property
at the site now in use, and one bound is tighter. `removed_tests.json` holds each node's purpose, assertion, reason,
replacement and `coverage_reduced: false`. `tests/test_m86_regression_audit.py` (4 tests) checks the record by AST:
every removed node is absent from M85's sources, every named replacement exists, and every disposition is one of
retired, renamed, parameterization, consolidated and accidental.

## 3. Restored coverage

Nothing needed restoring. The retired eight-site test describes a hook M85 removed; the composer test replaces it.

| # | Question | Class |
|---|---|---|
| 2 | What were the ten removed tests? | VERIFIED (all in test_m84_framing.py; 1 retired, 8 renamed, 1 consolidated) |
| 3 | Was coverage lost? | VERIFIED (none; one bound tightened) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
