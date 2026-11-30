# X100T milestone 31: feature refinement (Gate 6)

*FujiMod by Jake Teton-Landis (GPL-2.0); the hide-films rules (the last shown film stays, card IDs 200–215) follow FujiMod's published behavior, and no code was copied. X100T research and development by Bryce Joles.*

2026-11-19. **No camera. Nothing here is a firmware change.**

Tracker: `reports/m31-prov/fujimod_tracker_m31.json`, from `reports/m31_tools/build_tracker_m31.py`. It has **0 status changes**:

- 4 EMULATOR_ONLY, 52 NOT_IMPLEMENTED;
- hide-films stays EMULATOR_ONLY;
- recipe-exif stays NOT_IMPLEMENTED, with a note added.

## Hide films (`src/x100t_dev/hide_films_page.py`)

**Defect found and fixed in M31.** In Python, `13.0 == 13` and `True == 1`, so `set_hidden` accepted floats and bools that equal a valid ID. A float was then saved as `13.0` and silently dropped on the next read, because the reader keeps exact ints only.

Only exact `int` IDs are accepted now. The pre-change copy is `reports/m31-prov/hide_films_page.py.m30`. Test: `test_bool_and_float_equal_to_valid_ids_are_refused`.

Tests in `tests/test_m31_features.py` cover:

- invalid IDs (−1, 24, 199, 216, 999, `'13'`, `13.0`, `None`);
- bools and floats;
- invalid IDs already in SETTINGS.JSN, which are read but dropped on save;
- card files outside 200–215 or with a bad name, which are not rows;
- the last shown film;
- invalid JSON, which is refused and never overwritten;
- a byte-identical second save.

In `tests/test_m31_gates.py`, clearing the page restores the original settings exactly.

## Recipe EXIF (`src/x100t_dev/recipe_exif.py`)

The reference shot is a real emulator JPEG, `reports/custom-run/m29-hb-cc-c4/DSCF0001.JPG`. Its Exif APP1 is 65,468 bytes, which leaves 67 bytes of growth.

| Test | Result |
|---|---|
| `test_room_is_54_characters_on_the_reference_shot` | 12-byte entry + 54 characters + NUL = 67 |
| `test_exactly_full_segment_is_accepted` | 54 characters give a segment length of exactly 0xFFFF |
| `test_68_bytes_of_growth_is_refused` | 55 characters (68 bytes) are refused; nothing is written |
| `test_long_recipe_name_is_shortened_to_fit` | only the name shrinks; the fixed fields are kept |
| `test_fixed_fields_one_character_too_long_are_refused` (gates) | fixed fields that do not fit are refused |
| `test_idempotent_same_recipe_and_refusal_of_another` (gates) | the same recipe is a no-op (the same object is returned); another recipe is refused |
| `test_thumbnail_and_makernote_survive` (gates) | the IFD1 thumbnail (parsed from the TIFF structure) and the MakerNote are byte-identical |
| `test_bytes_after_the_exif_segment_are_unchanged` | the image data is untouched |
| `test_ifd0_tags_stay_sorted` | ImageDescription is inserted in tag order |
| Refusals | not a JPEG, no Exif, non-ASCII text, invalid recipe, in-place rewrite, overwrite |

**Gate 6 count: 29 feature tests** (25 in `test_m31_features.py` with parameters, 4 in `test_m31_gates.py`). The brief asked for at least 15.

## What remains

Recipe EXIF in the camera needs stock's EXIF writer located, plus a hook. Hide films in the camera needs a lib/menu port. Both are NOT_IMPLEMENTED or EMULATOR_ONLY, and any camera step is OFFLINE-REQUIRED.
