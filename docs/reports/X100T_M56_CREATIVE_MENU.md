# X100T M56: CREATIVE EFFECTS menu, settings and integration

*X100T research and development by Bryce Joles. Menu architecture as in M46.*

2026-12-02. Every screenshot here is an emulator screenshot (`reports/m56-prov/sheet-menu.png`); nothing is a proposed layout.

## Native menus

**SHOOTING MENU 6** (seven rows; the stock page's capacity):

| Row | With a recipe library | Without one |
|---|---|---|
| FILM EFFECTS | 35 | 35 |
| RECIPES | 36 | — |
| SAVE CURRENT SETTINGS | 37 | 36 |
| FAVORITE RECIPES | 38 | 37 |
| DUPLICATE RECIPE, DELETE RECIPE | 39, 40 | — |
| **CREATIVE EFFECTS** (new) | **41** | **38** |

**The pages:**
- CREATIVE EFFECTS > FILM BORDERS > BORDERS, STYLE.
- Page groups `0x1a` and `0x19`, page settings `0x3f4` and `0x3f5`.
- Stock lists, right-aligned values (edges measured: 35MM NEGATIVE 763, 35MM SLIDE 705, INSTANT 648, THIN BLACK 705, 35-TO-120 687), titles and icons.

**Placement:** the mod lists CREATIVE EFFECTS last whenever it rewrites the list after RECIPES, so recipe rows keep their numbers.

**Icon fix:** the mod's row and title icon table held 7 entries, fewer than the rows that already had icons. It now holds 16 (STATE `+0x980`, as allocated), and the install refuses more.

**All tabs reached:** SHOOTING 0–5, SET-UP 9–11, and PLAYBACK 6–8 in playback mode (`m56-n-tabs`).

## Settings

- **New values:** 11 (BORDERS) and 12 (STYLE), settings `0x3fb`–`0x3fc` (`fx_setting_index`, four entry sites). No identifier moved.
- **Compatibility:** old EFFECTS.BIN, C1–C7 sets and recipes read OFF and 35MM NEGATIVE. Out-of-range values are refused whole.
- **Recipes:**
  - keys `film_borders` and `film_borders_style` with FujiMod's lower-case enums, in the native parser and serializer and the host editor;
  - an invalid value refuses the whole recipe (host tests with sanitizers; `m56-n-recipe`: one of two listed);
  - a recipe = the same chosen by hand (pixels);
  - SAVE CURRENT SETTINGS writes both keys;
  - DUPLICATE copies bytes;
  - favorites reference files.
- **C2–C7:** each saved with a style, recalled after BORDERS OFF; values and image equal the same state chosen by hand (C1 in M55).
- **Restart:** media saved after stock power-off keep BORDERS ON, 35-TO-120, and the cold-boot shot is framed.

## Reset (scope chosen: shared)

**FILM EFFECTS RESET returns every photographic effect value to its default, FILM BORDERS included:** one reset for all effects, no second dialog.

Verified, focused:
- **OK:** all 13 values 0, and the shot = effects-off.
- **CANCEL and BACK:** every value kept (both run in M56).
- **Untouched:** recipes, C1–C7 and favorites are other stores, and stock SHOOTING MENU RESET is a different node.

## Future capacity

- **Now full:** SHOOTING MENU 6 and FILM EFFECTS are both at seven rows. CREATIVE EFFECTS has six free rows (DATE STAMP's page would be the second).
- **Reclaiming rows:**
  - a RECIPE MANAGEMENT page (SAVE, FAVORITE, DUPLICATE, DELETE) would free three top-level rows; not done (working controls kept);
  - a seventh SHOOTING tab is not proposed: its availability and the column's scrolling are unestablished;
  - page groups `0x2`–`0x7`, `0xa`, `0xd`, `0x15`, `0x18`, `0x1c`, `0x1d` and `0x2c` were free at install (M55 list).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
