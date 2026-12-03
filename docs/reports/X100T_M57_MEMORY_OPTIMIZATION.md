# X100T M57: memory

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-02. Static layout evidence from `memory_layout.py` on every build. A passing layout is not hardware evidence. Every region remains a **candidate**. **NO SAFE REGION VERIFIED.**

Budget file: `reports/m57-prov/budget.json` (`reports/m57_tools/budget.py`). M51 from `reports/m51-prov/budget.json`; M56 and M57 from the builds' `layout.json`.

## Result

| | M51 | M56 | M57 |
|---|---|---|---|
| Mod image (limit 327,680) | 299,428 | 320,424 | **289,712** |
| Headroom | 28,252 | 7,256 | **37,968** |
| `.text` (code, constants) | 76,456 | 90,176 | 95,504 |
| `.bss` in the image | 222,916 | 230,184 | 194,160 |
| Mod state used (limit 65,536) | — | 11,264 (+0x2c00) | 11,424 blocks + 36,168 `.state_bss` (ends +0xbd48) |

**Be clear about what this is.** M57 gained headroom by **moving**, not by shrinking:

- the halation tables (`x100t_halo_tables`, 36,168 bytes, zero-initialized, ours, not Taylor's engine) moved out of the image into the unused part of the mod state region;
- without that move, M57's image would have grown by **5,456 bytes** (DATE STAMP 3,551; settings format 3 and the setting table +963; recipe keys +441; the frame's clear-area helper +348; slots +8; pass changes +196; entry routines −8);
- **total candidate use rose by 5,456 + 160 bytes** (the new state blocks). It did not fall.

## The relocation

- `x100t_halo_tables` carries `section(".state_bss")`. The build's linker script places `.state_bss` NOLOAD at `memory_layout.STATE_BSS` (0x5f3000–0x600000), and `objcopy` leaves it out of `fx.bin`.
- **Checks** (`memory_layout.image_layout`): the section must lie inside `STATE_BSS` and above the end of the STATE blocks (`check_state_blocks`, +0x2ca0). Otherwise `LayoutError` stops the build. The full layout counts it in the mod state region's use.
- **Zeroing:** the installer requires the range to be zero before install (`LayoutError` "Mod state area is not empty") and writes zeros, as the image's own `.bss` was zero. The tables persist between shots exactly as before.
- **Same region, same lifetime:** the mod state region (0x5f0000–0x600000) is already the mod's, from boot to power-off. No new region is used. The spill region stays off by default (`X100T_FX_SPILL` unset), and no region is promoted to verified.
- **Unchanged:** the algorithms, Taylor's engines (`adapted/taylor`, `adapted/x100t/halation` sources byte-identical to `records/m56-end/sources.sha256`), every optimization level.

## Measured but not applied

`-Os` instead of `-O2`, measured per object (image bytes):

| Object | -O2 | -Os | Saved |
|---|---|---|---|
| `x100t_date_stamp.c` | 3,531 | 2,815 | 716 |
| `x100t_film_borders.c` | 6,341 | 4,326 | 2,015 |
| `x100t_light_leaks.c` | 2,650 | 2,514 | 136 |
| `x100t_still_effects.c` (code) | 5,780 | 5,460 | 320 |

These are not applied. The 16 KiB target was met without them, and the frame and stamp passes run per pixel row, so their instruction counts would have to be measured first. Clarity (performance-sensitive, M48) stays at `-O2`.

## Other candidates (documented, not done)

| Candidate | Bytes | Note |
|---|---|---|
| Pristine card tables (`pristine_records` 10,240, `pristine_children` 2,560) placed by the host in the menu data region | about 12,800 | the menu region has 433 KB free; needs a host-written table and a layout check |
| `tokens` (6,144) shared with another parse buffer | ≤ 6,144 | only if no two parses overlap: not proven |
| `text` and `save_text` (4,096 each) | 0 | used together when favorites are saved: they cannot share |

## Largest symbols (M57)

`tables` (chrome) 50,372; `x100t_halo_tables` 36,168 (now in mod state); `x70_grain_patterns` 32,768; `canvas` 30,720; `filtered` 16,384; `lanes` 12,288; `pristine_records` 10,240; `x70_grain_table` 8,192; `light` 6,144; `tokens` 6,144; `save_text` 4,096; `template_bins` 4,096.

## State blocks (M57 changes)

| Offset | Bytes | Block |
|---|---|---|
| +0x500 | — | freed (live values moved) |
| +0xb00 | 0x40 | pages: eight groups and eight titles (was 0x30) |
| +0x2400 | 0x150 | C1–C7 recipe records, 7 × 48 (was 0x134) |
| +0x2c00 | 0x80 | live values, 32 words reserved, 17 used |
| +0x2c80 | 0x20 | DATE STAMP report |
| +0x3000 | 0x8d48 | `.state_bss`: halation tables |

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
