# X100T milestone 37: end-to-end feature regression (Gate 5)

*X100T research and development by Bryce Joles. The `x100t-card-exchange-1` format is this project's own; FujiMod does not define or support it.*

2026-11-21. Emulator and host only. Nothing here is an in-camera implementation. **No mod code changed in M37.**

## The workflow, rerun

| Step | Result |
|---|---|
| Card | M34's exchange card (`reports/m34-prov/cards/exchange.json` → `from-exchange.json`), unchanged; the round trip stays exact (`test_exchange_card_round_trip_is_exact`) |
| Apply the card-film recipe (C3 = hidden card film 202) | `m37-exchange-c3`: the recall is **complete**; the live film (profile byte 0xC97BDB, read by `SLOTS`) is **26**; the seven slot bytes stay `[3, 20, 15, 14, 11, 13, 1]` (a recipe recall does not touch C1–C7); the four pickers are identical |
| JPEG | `1d507db2…`, 1,161,933 bytes. Against `m36-exchange-c3` (`52ab2989…`): **3 bytes differ**, the seconds digit of EXIF DateTime (306), DateTimeOriginal (36867) and DateTimeDigitized (36868): `00:00:28` → `00:00:29`. The M37 drive has extra `SLOTS`/`WAIT1` tokens, so the shot is taken one emulated second later. **Decoded pixels are identical and the MakerNote is identical** |
| Restart | `--halt --save-media`, then a reboot from that media (`m37-exchange-restart`): live film 26 at boot, card film 202 still current, its row present, the JPEG identical to the pre-restart one |
| Host recipe EXIF on the M37 shot | ImageDescription `FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0`; MakerNote and DateTime unchanged; pixels identical; tagging twice gives identical bytes; **54 characters fit, 55 are refused** (`ExifError`) |

## Refusals (host tier, in the regression; unchanged since M33–M36)

| Case | Test |
|---|---|
| A card film missing from the card | `test_save_refuses_a_card_film_that_is_not_on_the_card` (M34) |
| Invalid identifiers (`216.JSN`, 13-character names, `20A.JSN`, …) | `test_card_film_names_follow_the_mod` (M34) |
| Malformed exchange documents (bool or float IDs, 216, duplicates, a bad slot, a missing recipe, a wrong schema) | `test_exchange_refuses_invalid_documents` (M33) |
| ImageDescription over 54 characters | M32/M33/M36 tests and `test_exif_on_the_m37_card_film_shot` |

## Tests added

`tests/test_m37_scenarios.py`: `test_exchange_card_recipe_state_slots_and_restart`, `test_exchange_jpeg_differs_from_m36_only_in_the_three_timestamps`, `test_exif_on_the_m37_card_film_shot`.

Tracker: **4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED**, no status change (`reports/m37-prov/fujimod_tracker_m37.json`).
