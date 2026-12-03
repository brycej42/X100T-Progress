# X100T M57: settings format 3 ("settings format version 2")

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-02. The milestone calls this "settings format version 2". The record's `version` field already used 2 for the M45–M56 files, so the new record is **format 3** in the file. This document uses "format 3" throughout.

## 1. Where the 16-value limit came from

| Layer | M56 | Effect |
|---|---|---|
| File record (`struct fx_settings_file`, `mod/x100t_fx_settings.h`) | `FX_FILE_VALUES = 16`; each set was 36 bytes (present, values[16], recipe[16]) | the hard limit |
| Load check (`accept`) | exact `set_bytes == 36`, exact `bytes == 512` | a larger set could not be read |
| Live table (`x100t_fx_values`, STATE + 0x500) | 16 words (64 bytes) | the next block started at +0x540 |
| Setting IDs (`fx_setting_index`, `x100t_still_entry.S`) | arithmetic over three ranges | a fourth range needed new code in four entry routines |
| Recipes (`struct fx_recipe`) | values[13] in a 44-byte record | grew with each effect |

So the limit came from the serialized format together with the in-memory layout, not from stock code. Stock limits nothing here. C1–C7 effect values live **in the mod's own file**, never in stock's custom-setting storage, which this work does not touch.

## 2. Readers, writers, initializers, resets and bounds checks (audit)

| Kind | Where |
|---|---|
| File read | `read_next`, `opened_read`, `did_read`, `closed_read` → `accept` / `accept_earlier` → `finish_load` |
| File write | `pack` → `made_folder` → `opened_write` → `did_write` → `closed_write` → `opened_verify` → `did_verify` → `verified` → `save_done` |
| Live values | `x100t_fx_values` (still pass, menu `x100t_read_entry` and `x100t_write_entry`, `fx_settings_changed`) |
| Slots C1–C7 | `x100t_fx_profiles.c` (`capture`, `fx_profiles_committed`, slot reset, recall) |
| Recipes | `x100t_fx_recipes.c` (`effect_keys`, apply loop over `FX_EFFECT_COUNT`, serializer) |
| Initializers | `clear_file`; installer zeroes STATE + 0x2c00 (0xa0 bytes) |
| Resets | `x100t_fx_confirm_ok`: every `FX_SETTING_COUNT` value set to its default (0); slot reset clears `FX_FILE_VALUES` |
| Bounds | one table, `fx_limits[FX_EFFECT_COUNT]` (`FX_LIMITS`), read by `in_range`, the earlier-format checks and the recipe parser's enum tables |

## 3. Options considered

| | A: fixed capacity (32 values) | B: stable IDs with explicit lengths (TLV) |
|---|---|---|
| Record | one 512-byte record, eight 52-byte sets | variable-length entries, per-entry ID and length |
| Code | the same load and save; a larger set | a parser, a writer and a size bound per entry |
| Unknown values | kept in place (indices past `FX_EFFECT_COUNT`) | kept by ID |
| Bounds | one table | per entry |
| Image cost | about +1 KB | several KB, and a variable-size buffer |
| Atomicity | the same two-file alternation | the same, but variable size complicates the read-back compare |

**Chosen: A.** Value indices are already stable file keys (the header documents each one), and every value's default is 0. A fixed record keeps the read-back compare, the CRC and the 512-byte size. The space of 32 values per set holds 15 more effects. B's flexibility would cost code in the 320 KB image without a present need.

## 4. Format 3

Files `FUJIMOD/FXSETS.BIN` and `FUJIMOD/FXSETS.ALT`. Each is one 512-byte record, magic `FXST` (0x54535846), version 3.

| Offset | Bytes | Field |
|---|---|---|
| 0 | 4 | magic `FXST`: format 3 and every later format (the version field counts from here) |
| 4 | 4 | version 3 |
| 8 | 4 | generation (the newer file wins) |
| 12 | 4 | bytes 512 |
| 16 | 4 | sets 8 (C1–C7, then the current set) |
| 20 | 4 | set bytes 52 |
| 24 | 4 | values count: the highest number of values any build that wrote this file knew (17 now), at most 32 |
| 28 | 4 | reserved 0 |
| 32 | 8 × 52 | per set: present (4), values[32] (one byte each), recipe name[16] |
| 448 | 60 | reserved 0 |
| 508 | 4 | CRC-32 (IEEE) of bytes 0–507 |

- **Values:** indices 0–16 are known (grain roughness … DATE STAMP corner). Indices 17–31 are kept as they are: a later build's values survive a save by this build, and they are never read as settings here.
- **Defaults:** every value's default is 0. A value a file or recipe does not hold reads as its default.
- **Check:** a record is whole or ignored: size, magic, version, sizes, value count from 1 to 32, CRC, and every known value below its limit. A known value out of range refuses the whole record (status −2).
- **Later formats:** magic `FXST` with version above 3 returns −4 (`FUTURE_FORMAT`). The store's format word then carries `READ_ONLY_FLAG` (0x100), and every save is refused with −5 (`READ_ONLY`), so this build never overwrites a later file. A valid format 3 file beside it still loads.

## 5. One setting table

`x100t_fx_setting_slots[32]` covers the mod's stock setting IDs 0x3e0–0x3ff. Each entry is a value index or a kind: 0xfd page, 0xfe action row, 0xff stock. The C code (`fx_setting_index`) and the four entry routines (`x100t_still_entry.S`, macro `SLOT`) read the same table. A new effect therefore needs one table entry, with no new branch arithmetic.

| IDs | Use |
|---|---|
| 0x3e0–0x3e7 | values 0–7 (FILM EFFECTS) |
| 0x3e8–0x3eb | recipe action rows |
| 0x3ec–0x3ef | values 13–16 (DATE STAMP) |
| 0x3f0–0x3f7 | pages (seven used) |
| 0x3f8–0x3fc | values 8–12 (LIGHT LEAKS, FILM BORDERS) |
| 0x3fd–0x3ff | free (passed to stock) |

`tests/test_m57_settings.py::test_setting_ids_agree_between_c_assembly_and_menu` checks the table against `fx_menu.SETTING_IDS`, `PAGE_SETTINGS`, the action rows and `FX_LIMITS`.

## 6. Capacity and memory

| Resource | Used | Capacity | Left |
|---|---|---|---|
| Values per set | 17 | 32 | 15 |
| Setting IDs in 0x3e0–0x3ff | 29 (17 values, 4 actions, 8 page IDs reserved) | 32 | 3 (0x3fd–0x3ff); one page ID is also unused |
| Page groups (`FX_PAGE_SLOTS`) | 7 | 8 | 1 |
| Row and title icons (`ROW_ICONS`) | see `X100T_M57_HANDOFF.md` | 16 | — |
| Card file | 512 bytes | 512 | 60 reserved |

| Memory | M56 | M57 |
|---|---|---|
| File record in RAM (`x100t_fx_file`, STATE + 0xc00) | 512 | 512 |
| Load and save buffers (`candidate[2]`) | 1,024 | 1,024 |
| Live values | 64 bytes at STATE + 0x500 | 128 bytes reserved at STATE + 0x2c00 (17 words used) |
| C1–C7 recipe records | 7 × 44 = 308 | 7 × 48 = 336 |
| `x100t_fx_settings.c.o` (image) | 7,203 | 8,166 (the earlier-format reader, the setting table, read-only state) |

Beyond 32 values per set, or beyond the setting ID span, a later format needs a larger record or a second ID span. The `FXST` magic and the version field are there for that.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
