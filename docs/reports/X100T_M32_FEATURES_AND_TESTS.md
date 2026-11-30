# X100T milestone 32: features and tests (Gate 6)

*FujiMod by Jake Teton-Landis (GPL-2.0); hide-films rules follow FujiMod's published behavior, nothing copied. X100T research and development by Bryce Joles.*

2026-11-19. **No camera. Nothing here is a firmware change. Recipes C1–C7 and film behavior were not changed.**

## Hide films

"On-camera" in the brief means the emulator mod (`mod/x100t_fx_recipes.c`) plus the host page model (`src/x100t_dev/hide_films_page.py`). Nothing runs on a camera.

| Check | Result | Evidence |
|---|---|---|
| The list shows built-ins 0–23 and card films 200–215 | yes | `test_page_ids_are_exact_ints_within_0_to_215` |
| Toggling writes `films.hidden` | yes | `test_toggle_writes_films_hidden` |
| Invalid IDs (bool, float, string, None, 24, 199, 216, −1) are refused | yes | M31 fix plus M32 tests |
| A hidden film still applies through a recipe | yes | C5 → film 12 (hidden) applied |
| JPEG unchanged when the film is hidden | **yes**: identical JPEG SHA-256 and image plane | `m32-page-hidden-c5-full` vs `m32-page-unhidden-c5-full` (same card except `films.hidden`) |
| The currently selected film stays highlighted | **NO: defect** | see below |

**Defect (found in M32, not fixed).** `publish_cards` in the mod builds picker rows once, when SETTINGS.JSN loads, and keeps the camera's film at that moment.

A recipe that then selects a hidden film leaves the current film without a row in all four pickers (shooting menu, Fn, custom, Q). In the run, `film_set` is 12 and none of the pickers contains 12. With the unhidden card, every picker contains 12. The stock picker therefore cannot highlight the current film.

The fix would republish rows after a recall. That changes emulator-mod film behavior, which the brief rules out for this milestone, so it was not made. `test_known_defect_hidden_current_film_has_no_picker_row` records the defect and must be updated when it is fixed.

Tracker: **EMULATOR_ONLY, unchanged** (it already was), with the defect noted.

## Recipe EXIF (`src/x100t_dev/recipe_exif.py`)

| Check | Result |
|---|---|
| 54 ASCII characters fit; 55 and 60 are refused | yes |
| APP1 ≤ 0xFFFF and the next marker intact | yes |
| Tagging twice gives identical bytes | yes |
| Only IFD0 ImageDescription is added. Every other IFD0, Exif-IFD and IFD1 tag (values dereferenced) is unchanged, including DateTime 0x0132, DateTimeOriginal 0x9003, DateTimeDigitized 0x9004 and MakerNote 0x927C | yes |
| Decoded pixels identical (4896×3264) | yes |

Tracker: **NOT_IMPLEMENTED, unchanged** (host transform only).

## M32 tests (43)

| File | Tier | Tests |
|---|---|---|
| `tests/test_m32_gates.py` | host | 19: strict ledger counts, rebuild, r2 at every EXACT site, the F03 shape, F03 callee audit, F10 bound and its mutation, boundary classifier, edge block +1 byte, 6 boundary mutations, DMA maps, the 46 unchanged, AAPCS-only refusal, positive counterparts |
| `tests/test_m32_features.py` | host | 11: pixels, only ImageDescription differs, timestamps and MakerNote, twice identical, segment limit, 54/55/60 characters, IDs, toggling, tracker |
| `tests/test_m32_scenarios.py` | replay | 13: whole-candidate watch, 0 candidate writes over 11 stages, language change and restore ×2, language word round trip, edge blocks, unsupported paths, patched-language control, registers vs writes, hidden film output, the known picker defect, mod CPU-store control, reader trace |
