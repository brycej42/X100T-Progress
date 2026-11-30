# X100T milestone 34: card-film recipes and the exchange round trip (Gate 2)

*X100T research and development by Bryce Joles. Card-film naming follows the emulator mod's own rules (`fx_card_id`, `loaded_card`), which follow Jake Teton-Landis's film_identity_lookup; nothing copied.*

2026-11-19. Host tools and emulator only.

## Editor changes (`src/x100t_dev/recipe_editor.py`, `recipe_exif.py`; pre-change copies in `reports/m34-prov/*.m33`)

- **`card_film_id(name)`.** A card film is named by its file, exactly as the mod accepts it:
  - three digits (ID 200–215), up to five more characters, then `.JSN` or `.JSO`, 7–12 characters in all;
  - letter case is ignored.
  - `2020.JSN` is ID 202, as in the mod; `202chrome.jsn` (13 characters) is refused, as in the mod.
- **`Recipe.validate`** accepts such names. `native_only=True` refuses them, because card films are emulator-mod films.
- **`CardLayout.save`** refuses a card-film recipe whose film file is not on the card, because the mod would refuse it. Nothing is written in that case.
- **`recipe_exif.summary`** codes a card film by its ID (`C202`). Before, it raised KeyError.
- The pickers keep stock's order (built-ins in stock order, then card films by ID), as the mod publishes them. No ordering logic was added to the host tools.

## Round trip

`reports/m34_tools/make_exchange_card.py`:

1. Builds the card with the editor (C1 Sepia, C2 Provia, C3 `202.JSN`, C4 Velvia, C5 `201.JSN`) and the hide-films page (hidden 0, 5, 202).
2. Exports it to `x100t-card-exchange-1` (`reports/m34-prov/cards/exchange.json`).
3. Converts it back to the card layout (`from-exchange.json`) and boots that.

| Run | Recall | Live film | Rows | JPEG |
|---|---|---|---|---|
| `m34-exchange-c3` | complete, all keys accepted, none rolled back | 26 (card 202, hidden) | 202 listed while current; 0 and 5 hidden | **byte-identical** to M33's hand-written card-film run (`52ab2989…`) |
| `m34-exchange-c5` | complete | 25 (card 201, visible) | 202, 0 and 5 hidden | Pro Neg. Hi base plane |

The image is unchanged by where the recipe came from. Recipe EXIF changes only ImageDescription (M32/M33 tests).

Tests: `tests/test_m34_features.py` (21: naming against the mod source, validation, refusal of a missing card film, the EXIF code, exact round trip, editor validity of every exchanged recipe, tracker) and `tests/test_m34_scenarios.py` (the emulator runs).
