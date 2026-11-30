# X100T milestone 12: Q-menu icon research

*FujiMod and its custom-icon method by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static analysis of X100T 1.11 (`8c84b29e…`) and emulated rendering. Renders `reports/m12-icons/`; script `reports/m12_q_render.py`.

## What the Q tile draws (VERIFIED THROUGH EMULATION and from the bytes)

| Item | Finding |
|---|---|
| Source | Each card film has two vector icons: picker (`PICKER` 36 × 36) and Q (`Q` 80 × 48); the Q icon is a separate asset, not the picker icon scaled |
| Coordinates | Picker view box 0 to 36 by 0 to −36 (header floats at `0x28`–`0x34`); Q path extents x 5.5–73.5, y −46 to −2 |
| On screen | The Q tile's canister is about 68 × 39 px at the panel's 720 × 480; the digits use the canister's interior, not the old glyph box |
| Why the M11 digits failed there | They were sized from the original 13-point glyph's box, about 40 % of the interior width; horizontal segments came out as 2–3 px stubs and the stroke that separates 5/6 and 8/9 as a 1 px line. No Q-specific boldening transform was found or needed to explain it |
| Fill | Cut-outs from the filled canister, as before; edges are smoothed in the emulator's raster (anti-aliasing on hardware UNKNOWN) |

## Parser (VERIFIED IN ORIGINAL X100T FIRMWARE, partial)

The only code that builds the `GVFF` magic is at `0x979a9c`, inside a routine starting near `0x979a00`:

The routine loads the blob pointer from offset 8 of its object. At `0x979a9c`–`0x979aa8` it builds the constant `0x46465647` (`GVFF`) from two 16-bit halves and compares it with the blob's first word. It then reads two floating-point view-box values at blob offsets `0x28` and `0x30`. Later it reads three element counts: at `0x14`, for elements of `0x54` bytes (`0x979b44`); at `0x18`, for 4-byte elements (`0x979b80`); and at `0x1c`, for 8-byte elements (`0x979bcc`).

Allocations go through `0x97b320`, frees through `0xbdb914`; per-object parsing continues in `0xb99a00`, `0xb97e00`, `0xb97fd8`, `0xb98dd0`, `0xb9916c`. Our icons' header counts: `0x14` = 2, `0x18` = 3, `0x1c` = 0, unchanged by our edits.

## The uniform-size rule (Task E)

**UNKNOWN.** The milestone 11 observation stands: records of 80, 100 and 110 points drew nothing; 85, 90, 95 and 105 drew. The header fields above are not point counts of the path record, and none was changed, so the cause lies in the per-object parsing not traced here. INFERRED candidates: a count read from the record header at `+0x14`–`+0x28` (for example the `0x29a` word), or an alignment of the segment array. The proven 105-point shape is kept.

## Candidates

| | Design | Geometry | Q result |
|---|---|---|---|
| A | Seven-segment (milestone 11) | From the old glyph box; gapped segments | Hard pairs differ by a 1 px line |
| B | **3 × 5 block numerals** | From the canister interior (between perforations, inside the outline), 62 % of its height, solid cells that touch but never overlap; at most 8 rectangles per number | Hard pairs differ by a whole 7 × 7 px block |
| C | Q-specific geometry | Supported natively: the Q icon is its own asset, so B already uses the Q interior | Same as B |
| D, E | Larger canister area, alternate symbols | Not needed after B | |

B is now the default for slots 5–16 (`film_assets.ICON_STYLE = 'blocks'`); `segments` remains selectable for comparison. Slots 1–4 keep their milestone 10 numerals byte for byte.

## Measured (`reports/m12-icons/q-pairs.json`, Q crop 104 × 64 px)

| Pair | Segments: differing px (strong) | Blocks: differing px (strong) |
|---|---|---|
| 5/6 | 60 (50) | 49 (30) |
| 8/9 | 60 (50) | 49 (30) |
| 10/11 | 190 (146) | 382 (343) |
| 11/12 | 218 (158) | 355 (311) |
| 12/13 | 120 (90) | 98 (65) |
| 14/15 | 130 (86) | 168 (144) |
| 15/16 | 60 (50) | 49 (35) |

Pixel counts do not measure readability: in B the 5/6 and 8/9 difference is one solid block; in A it is a thin line of similar area. Native-size sheet: `reports/m12-icons/q-compare-native.png` (top A, bottom B).
