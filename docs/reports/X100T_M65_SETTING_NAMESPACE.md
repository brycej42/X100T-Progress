# X100T M65: setting ID namespace and capacity

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track A, settings part. The pages and icons are in `X100T_M65_NATIVE_MENU_ARCHITECTURE.md`.

## 1. Why the IDs stopped at 0x400

The limit was the mod's own, not stock's.

**Stock dispatch bounds** (X100T 1.11 static analysis):

| Routine | Address | Settings handled |
|---|---|---|
| Read | 0x8a35b8 | 1–0x33d |
| Write | 0x8a9bb8 | 1–0x33d |
| Apply | 0x10810bc | 0xa–0x336 |
| Translate | 0x108e2b0 | 5–0x306 |
| Value table | 0x8b51c0 (pointers at 0xb58580) | 0–0x345 (`VALUE_TABLE_SETTINGS` 0x346) |
| Value-lookup switch | 0x108bc04 | 0xa–0x2e5 |

The mod's four entries (read, write, apply, translate) see every ID from 0x3e0 before stock does. They classify it through `x100t_fx_setting_slots[]` and send everything else to stock's displaced word. No stock routine is reached with an ID at or above 0x3e0. So the end of the mod's range is a mod-owned constant:
- M57: 32 IDs, `cmp r12, #32`.
- M64: 48, `cmp r12, #48`.

The 0x400 boundary was M64's 48-ID table, not a stock limit.

## 2. Options evaluated

| Option | What | Decision |
|---|---|---|
| A: expand the range | a longer slot table, same entries | **chosen**: span 128 (0x3e0–0x45f), `FX_SETTING_SPAN 128u`, `cmp r12, #128` |
| B: logical namespace with translation | IDs mapped to a private space at the entries | not needed. Stock never sees the mod's IDs, so there is nothing to translate; it would add a table and a lookup on every menu call |
| C: context-specific reuse | one ID meaning different settings on different pages | rejected. The commit log, persistence and recipe keys identify a setting by ID alone; reuse would make them ambiguous |
| D: consolidated descriptors | one descriptor per setting instead of parallel tables | partly. The slot table is already that descriptor (kind or value index per ID); M65 also shares one icon bitmap between rows (architecture note) |

**Span 128:**
- The table is 128 bytes.
- Every slot not given a kind is S, which sends the ID to stock's displaced word, as before.
- IDs past the span (≥ 0x460) still reach stock's routines unchanged, as any ID past 0x40f did in M64.
- A wider span changes one constant and the table.

## 3. Occupancy (default build)

| Range | Use |
|---|---|
| 0x3e0–0x3e7 | effect values 0–7 |
| 0x3e8–0x3eb | actions (A) |
| 0x3ec–0x3ef | DATE STAMP values 13–16 |
| 0x3f0–0x3f7 | page settings (P), 8 pages |
| 0x3f8–0x3fc | LIGHT LEAKS 8–10, FILM BORDERS 11–12 |
| 0x3fd–0x3ff | NEGATIVE 17, MONOCHROMATIC COLOR 18–19 |
| 0x400 | UPDATE RECIPE (A) |
| 0x401–0x45f | free (S): **95 IDs** |

## 4. Persistent capacity (settings format 3)

- Records are 512 bytes, with 32 values per set and 8 sets (C1–C7 and the live set).
- 20 values are used: 0–19. 12 values are free per set.
- An ID's slot names its value index, so new IDs do not change the record layout.
- The recipe schema stays version 1.

## 5. Evidence

**Default build** (`tests/test_m65_native_menu.py`):
- 128 entries;
- 0x3fd–0x3ff hold NEGATIVE and MONOCHROMATIC COLOR;
- 0x401–0x45f are S.

**Capacity build** (`X100T_FX_DEFINES=X100T_DIAGNOSTIC_CAPACITY`, development only, never installed by default):
- page settings 0x410–0x414;
- NEGATIVE moved to 0x43f;
- MONOCHROMATIC COLOR moved to 0x45e–0x45f, the span's last two IDs.

Approved emulator run `m65-a-diag` (final build) drove:
- NEGATIVE through native keys at 0x43f;
- MONOCHROMATIC COLOR at 0x45e–0x45f;
- stored values 17–19 = 1, 5, 12.

The cold boot of its card, `m65-a-diag-b`, loaded them back. Checks are in `reports/m65-prov/checks/diag.json` (`reports/m65_tools/diag_check.py`).

**Existing tests:** dated M65 corrections in `test_m57_settings.py` and `test_m64_recipe_update.py` (also `test_m56_borders.py` and `test_m64_mono_color.py` for the page block; `TEST_RESULTS.md`):
- the table parser takes the default branch;
- 128 entries;
- `cmp r12, #128`.

None was weakened.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
