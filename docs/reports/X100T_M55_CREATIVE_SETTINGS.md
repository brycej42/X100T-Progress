# X100T M55: creative settings architecture

*X100T research and development by Bryce Joles. Recipe key names and enums follow FujiMod's schema (read only).*

2026-12-02. Shared architecture for every photographic effect setting, extended once in M55 for LIGHT LEAKS.

## One table of effects

The effect values are one indexed table (`enum fx_setting`, `x100t_fx_settings.h`), stable as file keys:

| Index | Setting | Name | Range | Default |
|---|---|---|---|---|
| 0–7 | `0x3e0`–`0x3e7` | grain, halation, Color Chrome, FX Blue, halation size, clarity (unchanged) | as before | as before |
| **8** | **`0x3f8`** | LEAKS | 0–2 | 0 OFF |
| **9** | **`0x3f9`** | COLOR | 0–2 | 0 WARM |
| **10** | **`0x3fa`** | EXPIRED | 0–1 | 0 OFF |

**Why the IDs jump:**
- `0x3e8`–`0x3eb` belong to the recipe action rows and `0x3f0`–`0x3f3` to the pages.
- `fx_setting_index()` and the four entry sites map `0x3f8`–`0x3fa` to indices 8–10. No existing identifier moved.

**Shared code:** reads, writes, applies, commit, limits, file I/O, C1–C7 copies, reset, the pass and the recipe parser and serializer are all loops over this one table. Adding an effect means one index, one limit, one name and one page row.

## Storage and compatibility

| Store | Change | Old data |
|---|---|---|
| Live values (STATE `+0x500`) | 8 → 11 words, block 32 → 64 bytes, in place (the space before `+0x540` was unused) | — |
| EFFECTS.BIN (`struct fx_settings_file`, 16 values per set) | none; values 8–10 were never written | old files read OFF, WARM, OFF |
| C1–C7 profile sets | none (same 16-value sets) | same |
| Recipe struct (`struct fx_recipe`) | 38 → 42 bytes; STATE `+0x2400` array 0x10c → 0x126 | runtime only |
| Recipe files | three optional keys, FujiMod's lower-case enums: `light_leaks` off/subtle/strong, `light_leaks_color` warm/red/rainbow, `light_leaks_expired` off/on | recipes without them load as OFF, WARM, OFF |

**Invalid values:**
- An out-of-range stored value is refused by the file's range check (the whole record), as before.
- An invalid recipe value refuses the whole recipe (transactional, as for every key; host tests cover capitalized and unknown spellings).
- The host editor validates the same enums.

**Reset:**
- FILM EFFECTS RESET loops over all eleven values, setting each to 0.
- Stock SHOOTING MENU RESET, recipes, C1–C7 and favorites are other stores and are untouched.

## Memory

| Item | Bytes |
|---|---|
| Image growth for settings, menu, recipes, C1–C7 and reset integration | +544 (313,060 → 313,604) |
| Image headroom | 14,076 |
| Menu data | one page node, three value rows, the page's texts and one icon (menu region, not the image) |
| STATE | two blocks grown in place; high-water unchanged (`+0x2c00`) |
| Scratch lease | 503,168 (unchanged) |
| Spill | off |

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
