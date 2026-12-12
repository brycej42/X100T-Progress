# X100T M65: native page and icon architecture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track A, pages and icons. The settings part is in `X100T_M65_SETTING_NAMESPACE.md`.

**Status:** the mod-owned limits are raised, and a development-only build exercised every new capacity in the approved emulator. No placeholder reaches the default build. This is an architectural change, not a photographic feature.

## 1. Limits found (M64)

| Limit | M64 | Owner | M65 |
|---|---|---|---|
| Page slots | 8 groups + 8 titles at STATE + 0xb00 (0x40) | mod | **16** + 16 at STATE + 0x1500 (0x80), `FX_PAGE_SLOTS 16`, `fx_menu.PAGE_SLOTS` |
| Row icons | 16 pairs at STATE + 0x980 | mod | **64** pairs at STATE + 0x1580 (0x200); the mod stops at the first 0 label (`ROW_ICONS 64`) |
| Page settings | 0x3f0–0x3f7, a range check | mod | any slot of kind P (`fx_page_setting`) |
| Menu groups | free stock groups | **stock** | 13 usable in all, 8 used, **5 spare** |

**Groups.** Stock opens a page by its group: the enter routine 0xf5a024 reads GROUP_ROOTS 0xb5929c [group]. The title switch 0x19eddf0 indexes group − 0xa, so groups below 0xa have no title and cannot carry a titled page. Stock-free groups (root 0):

- **Below 0xa, unusable:** 0x2–0x7.
- **Used:** 0x2e, 0x2f, 0x29, 0x28, 0x1a, 0x19, 0x18, 0x1d.
- **Spare, default title case:** 0x2c, 0x15, 0xd.
- **Spare, stock-specific title case:** 0xa, 0x1c. The mod replaces that case, as it already does for 0x28, 0x29, 0x19 and 0x1a.

Every spare group has a stock screen case, which the mod replaces with 0x2e's (screen switch 0x106fd8c). **The native page ceiling is therefore 13** unless pages share a group. Sharing would mean a dynamic root, swapped on entry by the page's parent row (not implemented; recorded as the next step).

## 2. Changes (default build)

**State layout**, inside the free STATE gap 0x1400–0x2000 that M64's UPDATE block (0x1400, 0x100) began:

| Block | Offset, size | Note |
|---|---|---|
| `x100t_fx_pages` | 0x1500, 0x80 | moved from 0xb00 (0x40) |
| `x100t_fx_row_icons` | 0x1580, 0x200 | moved from 0x980 (0x80) |
| `x100t_fx_mono_rows` | 0x1780, 0x20 | row-state pairs, Track C |
| `x100t_fx_raw` | 0x17a0, 0x60 | RAW CONVERSION films and report, Track B |

The old offsets 0x980 and 0xb00 are released. `memory_layout.check_state_blocks()` passes, ending at 0x2cc0. Mod state is unchanged at 48,456 bytes.

**Other changes:**
- **Nested pages:** a page may hold pages (`fx_menu`, `page(kids, address, label, NESTED_ICONS[label])`). The parent pointer node[7] and the per-group cursor are stock's.
- **Shared icon bitmaps (option D):** a row icon names a bitmap; several rows may name one bitmap. The capacity build's five DIAGNOSTIC rows share MONOCHROMATIC COLOR's bitmap and add no resource.

## 3. Capacity build (development only)

`X100T_FX_DEFINES=X100T_DIAGNOSTIC_CAPACITY`, with its own work directory (`fx-m65-diagnostic`). It is never the default. `fx_menu` and the slot table read the define, and both builds are covered by `tests/test_m65_native_menu.py`.

What it adds:
- **Pages:** DIAGNOSTIC 1 → 2 → 3 → 4 → 5, nested one in another in place of CREATIVE EFFECTS' NEGATIVE row, on the five spare groups 0x2c, 0x15, 0xd, 0xa, 0x1c (page settings 0x410–0x414).
- **NEGATIVE** inside DIAGNOSTIC 5, at setting 0x43f.
- **MONOCHROMATIC COLOR** at 0x45e–0x45f.
- **Icons:** 21 row icons listed (M64's limit was 16).

**Approved-emulator runs** (final build; `reports/m65_tools/runs.py diag`, `diag-b`; checks in `reports/m65-prov/checks/diag.json`):

| Check | Result |
|---|---|
| 13 page groups registered, 13 titles | pages block `2e 2f 29 28 1a 19 18 1d 2c 15 0d 0a 1c` |
| Each page opens with its title and icon (15 panels) | CREATIVE EFFECTS > DIAGNOSTIC 1 … 5 > NEGATIVE |
| NEGATIVE set ON through native keys; BACK six times to SHOOTING MENU 6 | value 17 = 1 |
| MONOCHROMATIC COLOR +5 −3 on ACROS (0x45e–0x45f) | values 18–19 = 5, 12 |
| MENU/OK re-entry of the whole chain | NEGATIVE shows ON |
| Cold boot of the kept card (`m65-a-diag-b`) | values loaded (load status 0), chain shown; one new shot beside the kept card's earlier one (same SHA-256) |

17 of 17 checks. The first version of the shot check expected one photo on the kept card. It now requires the earlier run's photo unchanged plus exactly one new photo.

## 4. Not done

- **Shared-group pages** (more than 13 pages): designed, not implemented.
- **Development-only diagnostic pages:** present only in the capacity build, as the brief allows. The default build has none (tested).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
