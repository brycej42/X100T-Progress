# X100T M64: native menu expansion

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. This records where M64's native rows went and what room is left.

## 1. Rows added

| Row | Place | Kind | Setting | Status |
|---|---|---|---|---|
| MONOCHROMATIC COLOR | SHOOTING MENU 6 > CREATIVE EFFECTS, fourth row | page (WARM-COOL, MAGENTA-GREEN; 19 values each) | page 0x3f7; values 0x3fe, 0x3ff | verified natively (`X100T_M64_MONOCHROMATIC_COLOR.md`) |
| UPDATE RECIPE | SHOOTING MENU 6, after DELETE RECIPE (listed while the card holds a recipe) | action, the library's rows as choices, stock's confirmation | 0x400 | verified natively except write failure, an emulator boundary (`X100T_M64_RECIPE_UPDATE.md`) |

**MONOCHROMATIC COLOR page:**
- Page group 0x1d: stock's default title and screen cases apply, as for groups 0x2f and 0x18 (checked by `tests/test_m64_mono_color.py`).
- It uses the last of the eight page slots (settings 0x3f0–0x3f7).
- Native runs `m64-m-page` and `m64-m-page-set` show CREATIVE EFFECTS with four rows, the page's title and icon, both rows, list scrolling and wrap (+9 → −9), and set values drawn right-aligned.
- Labels ±6…±9 were measured unshifted (runs `m64-m-extent6`…`9`, x 520–552/553) into `src/x100t_dev/fx_value_extents.json`. No label is unmeasured.

## 2. Capacity after M64

| Resource | Before M64 | After M64 | Note |
|---|---|---|---|
| Setting IDs 0x3e0–0x3ff | 2 free | 0 free | MONOCHROMATIC COLOR took 0x3fe–0x3ff |
| Classification span | 32 IDs | 48 IDs (0x3e0–0x40f) | UPDATE RECIPE at 0x400; 0x401–0x40f classified as stock's (unused) |
| Page slots (groups, settings 0x3f0–0x3f7) | 1 free | 0 free | a further page needs more slots in `x100t_fx_pages` |
| Row and title icons (16) | 2 free (14 used, run m58-n-page) | 0 free | MONOCHROMATIC COLOR's page title, then UPDATE RECIPE's row |
| CREATIVE EFFECTS rows | 3 | 4 | |
| SHOOTING MENU 6 rows (with a recipe on the card) | 7 (rows 35–41) | 8 (rows 35–42) | the page scrolls past 7, as stock pages do |

**Consequence:** the next native page or icon row needs one of these structural changes, recorded here so it is planned, not discovered:
- the page table at STATE + 0xb00 grows past 8;
- the icon table at STATE + 0x980 grows past 16;
- more IDs are classified above 0x40f.

Each is a layout change with its own test.

## 3. Rules kept

- Every row is a clone of a stock row type (MOVIE SET-UP value rows, SET-UP RESET actions) with stock's own confirmation, title and buttons.
- No helper text was added. Values speak for themselves; notes appear only where stock's confirmation has a note line (the file a recipe action names, or why it cannot run).
- Focalized UI was not integrated.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
