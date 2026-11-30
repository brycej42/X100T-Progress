# X100T milestone 36: recipe, card-film and EXIF regression (Gate 4)

*X100T research and development by Bryce Joles. The `x100t-card-exchange-1` format is this project's own; FujiMod does not define or support it.*

2026-11-19. Emulator and host only. Nothing here is an in-camera implementation.

## The workflow

| Step | Result |
|---|---|
| Build a card with the host tools | M34's `make_exchange_card.py`: the editor writes Sepia, Provia, `202.JSN`, Velvia and `201.JSN`; the hide-films page hides 0, 5 and 202 |
| Export and import it | `reports/m34-prov/cards/exchange.json` → `from-exchange.json`; the round trip is exact (`test_exchange_card_round_trip_is_exact`) |
| Load it in the emulator and apply the card-film recipe (C3 = hidden card film 202) | `m36-exchange-c3`: the recall is **complete**; the live film is **26** (card 202); its row is present while current; the four pickers are identical |
| Capture a JPEG | `52ab2989…`, **byte-identical** to `m34-exchange-c3` and to M33's hand-written card-film run (same image plane) |
| Restart | `--halt --save-media`, then a reboot from that media with no recall (`m36-exchange-restart`): card film 202 is still current, its row is present, and the JPEG is identical |
| Host recipe EXIF | ImageDescription `FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0`. MakerNote and DateTime are unchanged and decoded pixels are identical. Tagging twice gives identical bytes; 55 characters are refused |

## Refusals (host tier, in the regression)

| Case | Test |
|---|---|
| A card film that is missing from the card | `test_save_refuses_a_card_film_that_is_not_on_the_card` (M34) |
| Invalid identifiers (`216.JSN`, `202chrome.jsn` (13 characters), `20A.JSN`, …) | `test_card_film_names_follow_the_mod` (M34) |
| Malformed exchange data (bool or float IDs, 216, duplicates, a bad slot, a missing recipe, card 216, a wrong schema) | `test_exchange_refuses_invalid_documents` (M33) |
| ImageDescription limits (54 characters fit, 55 refused) | M32/M33/M36 tests |

Hidden-film behavior and stock order are preserved (`test_navigation_unchanged_by_the_m36_fix`).

Tracker: **4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED**, no status change.
