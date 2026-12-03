# X100T M49: recipe storage and memory

*Card layout after Jake's FujiMod (FUJIMOD/RECIPES, SETTINGS.JSN). Host library and exchange format ours (M39, M33). X100T research and development by Bryce Joles.*

2026-11-30. Evidence level: emulator, source and host tools. No camera; no physical SD card.

## Storage format (unchanged in M49)

| Item | Value | Where |
|---|---|---|
| Recipe file | `FUJIMOD/RECIPES/NAME.JSN`, one JSON recipe object, `"v": 1` | `recipe_editor.py`, `x100t_fx_recipes.c` |
| Record | the recipe object as written; the host editor writes every stock key plus the effects present | host tools |
| Identifier | the file name: 8.3, letters, digits, `_` and `-`, extension `JSN`, compared without letter case (FAT) | `fx_recipe_file_name` |
| Display name | `name`: up to 63 characters on the host; the camera shows printable ASCII, the first 27 glyphs (23 for a favorite) | `library_label` |
| Favorites | `SETTINGS.JSN` `"recipes": {"c1": "NAME.JSN", ...}` | unchanged since M24 |
| Card films | `FUJIMOD/FILMS/2NN*.JSN`; a recipe names one by file name | unchanged |
| Exchange | `x100t-card-exchange-1` (`card_exchange.py`), host library `x100t-recipe-library-1` | unchanged |

There is no schema change, so no migration is needed. The M49 test card is written by the host library through the exchange format: `card_exchange.to_card_spec(Library.to_exchange())`. A test confirms the card files equal what the host tools write. Host to card to camera is the round trip verified here. The camera writes no recipe files.

## Bounds

| Bound | Value | Behavior past it |
|---|---|---|
| Files listed | 32, the first by file name, in any card order | counted as beyond (`x100t_fx_library[4]`) |
| Directory entries walked | 1,024 | the walk ends through stock's terminal status |
| File size | under 4,096 bytes (the shared text buffer) | refused |
| JSON tokens | 384 | refused |
| Name characters | 27 shown | cut |

## Error handling (card evidence, run m49-lib-browse)

| Case | Result |
|---|---|
| Malformed or truncated JSON | refused, counted; boot and stock menus unaffected |
| Unsupported version | refused |
| A card film missing from the card | refused: never shown, never applied as PROVIA |
| Keys this body does not apply | left out as partial, so no row half-applies |
| Not 8.3, or not `.JSN` | ignored |
| No RECIPES folder | nothing listed; no RECIPES row |
| A stock refusal at apply time (for example DR against ISO) | the stock part rolls back and the effects are not touched; counted as apply refused |

## Memory

| Item | Size | Lifetime | Where |
|---|---|---|---|
| Parsed recipes | 32 × 38 = 1,216 bytes | from load to the next load | mod image (`x100t_fx_recipes.c`, static) |
| Listed names | 4 + 32 × 13 bytes | the same | mod image (`x100t_fx_directory.c`, static) |
| Mod image | 291,652 → 298,052 bytes (code, constants and zeroed data) | boot | candidate region at `0x5a0000`, checked against STATE (`0x5f0000`) at build |
| Report | 64 bytes | boot | `STATE + 0x2600` |
| Plan | 88 words (352 bytes) | boot, read only | `STATE + 0x2640`–`0x279f` |
| RECIPES node, children (33 pairs), records (33 × 8 words) | 44 + 264 + 1,056 bytes | boot | menu data (`menu.place`) |
| Reserved texts | 64 × 66 bytes, plus the RECIPES label | boot | the relocated text table |
| Row icon | 476-byte GVFF plus a catalog record | boot | bitmap catalog |
| Card read | the existing 4,096-byte text buffer and 384 tokens | one file at a time | shared with slot recipes and card films |

- Indices are bounded by `LIBRARY_MAX` everywhere: listing, parse, publish and apply.
- Apply refuses any position at or past the count.
- No allocation was added in image-processing memory. The 503,168-byte lease is unchanged.
- Ownership: the mod writes the children, texts and report. Stock reads the children and records as it reads any list.
- **Not verified:** the candidate region. Emulator operation does not establish physical memory safety. F14 UNKNOWN. Uncached bit inferred. NO SAFE REGION VERIFIED.
