# X100T M72 — half-step tone in recipes, C1–C7, RESET and the settings file

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority E. Emulator and host only.

## Recipe files (card JSON, `mod/x100t_fx_recipes.c`)

`highlight` and `shadow` are JSON numbers, as in the schema. Accepted text:

| Text | Before M72 | M72 |
|---|---|---|
| `1`, `-2`, `0`, `-0`, `1.0`, `1.00` | integer | integer, **unchanged**: same stock input, half value 0 |
| `1.5`, `-1.5`, `0.5`, `-0.5` (and trailing zeros: `1.50`) | refused | stock input of the lower neighbor plus the mod's half value |
| `2.5`, `-2.5`, `1.25`, `0.75`, `-0.4`, `1.55`, `1.05`, `0.50001`, `1.`, `1e0` | refused | **refused**: the whole file, never rounded or substituted |

* Other keys keep their rules. `color`, `sharpness` and `high_iso_nr` still refuse any fraction, and `white_balance_blue: 1.5` is still refused.
* `overrides` objects follow the same rules.
* **Writing (SAVE / UPDATE RECIPE):** `highlight` / `shadow` are written as `1.5`, `-0.5` and so on only while stock holds the anchor, which is exactly when the menu shows the half step and capture uses it. Otherwise the stock integer is written.
* There are no new keys, and nothing is written into an incompatible stock field.
* **Applying a recipe:** stock receives the anchor input through its own checked path (`fx_recipe_apply_stock`), and the mod receives the half value with the other effect values.
  * A recipe with an integer tone clears the half step.
  * A recipe without the key leaves stock unchanged and clears the half step, as every absent effect value reads as its default (M57).
  * The menu then shows stock's value.
* **Compare (M67 COMPARE WITH CURRENT):** a half-step difference reports as HIGHLIGHT or SHADOW (`effect_item` entries 5 and 6).
* **SETTING CONTROL (M66):** the half values belong to no GLOBAL group, as stock HIGHLIGHT / SHADOW belong to none.
* **Host recipe editor (`src/x100t_dev/recipe_editor.py`):** accepts the four half steps for `highlight` and `shadow`, and refuses them with `native_only=True`, since stock X100T has no half steps. Any other fraction is still refused.

## Settings file, C1–C7 and RESET

* The format-3 file (`FUJIMOD/FXSETS.BIN`) holds 32 value bytes per set. Values 20 and 21 were unused (zero) before M72. **The format and version are unchanged.**
  * Files written by M71 load with no half step.
  * M72's `values_count` is 22.
  * A later format is still refused for writing (`FUTURE_FORMAT`, `READ_ONLY_FLAG`; `test_future_format_refusal_is_kept`).
  * Out-of-range half values (≥ 5) make a record invalid, as for every value (`in_range`).
* C1–C7 save and load copy all value bytes with the stock slot (`x100t_fx_profiles.c` loops over `FX_EFFECT_COUNT`), so the slot's anchor and half step travel together.
* The mod's RESET (FILM EFFECTS RESET) clears every live value, including both half values.
* The in-RAM recipe record grew from 50 to 52 bytes. 7 × 52 = 364 bytes (0x16c) no longer fit the 0x160-byte block, so
  `memory_layout.STATE_BLOCKS` grows it to 0x170 at the same base 0x2400. The space 0x2560–0x2600 was free. The
  layout's overlap and bounds checks are unchanged and pass (`test_m64`, `test_m55`, `test_m56` block pins, dated
  M72 corrections).

## Tests

* `tests/test_m72_half_step_tone.py`:
  * all 9 levels of each key load as anchor and half (18);
  * integer texts are unchanged (6);
  * 10 other fractions are refused;
  * both keys in one recipe;
  * serializer and future-format checks.
* `tests/test_m25_recipe_editor.py` correction (2026-12-08): the "refused by both" test now uses −1.25, 1.7, 0.05, 2.5 and 1.55. A new test checks that −1.5 is accepted by both, and refused as a native value.
* `tests/test_parser_host.py` correction (2026-12-08): the override test's unsupported value is 1.25 (1.5 is now supported).
* The effect-table pins in `test_m47`, `test_m48`, `test_m57`, `test_m58`, `test_m64` and `test_m38` were extended by the two values, each marked "M72 correction (2026-12-08)" (TEST_RESULTS.md, M72).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
