# X100T milestone 11: card film icons for sixteen slots

*FujiMod and its custom-icon method by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Emulator only. Code `src/x100t_dev/film_assets.py` (`numbered_icon`, `segment_icon`); records `reports/custom-run/ic16-24` … `ic16-39`; sheets `reports/m11-icons-all.png`, `reports/m11-icons-surfaces.png`; region measurements `reports/m11-icon-surfaces.json`.

## Representation (VERIFIED THROUGH EMULATION and by reading the bytes)

| Item | Finding |
|---|---|
| Format | Stock vector resource, magic `GVFF`, kind 1; one path record at blob offset `0x100` |
| Path record | Point count at `+0x2c`, coordinate byte length at `+0x30` (= 8 × count), one segment byte per point (2 move, 4 line) at `+0x34`, then float pairs, 4-aligned, then a 4-byte zero trailer |
| ETERNA template (picker and Q) | 1,016 bytes, 78 points in 14 subpaths: 12 perforation rectangles of 5 points, one 13-point glyph, one 5-point canister outline |
| Winding | The outline is wound opposite to everything else, so perforations and glyph are **cut out** of the filled canister. Larger y is up |
| Catalog | Stock's 12-byte records hold width, height, kind and a pointer, not a size; the renderer reads the record's own count |
| Surfaces | Seven: shooting information, menu film row, film picker, Q menu, EDIT/SAVE list, custom slot page, SELECT list. Icon regions measured at 18–28 px per side (`m11-icon-surfaces.json`) |

## Design

| Slots | Glyph | How |
|---|---|---|
| 1–4 | Existing 12-point numerals | Unchanged: the four blobs are byte-identical to milestone 10, so the default build is unchanged |
| 5–16 | Seven-segment digits | Each lit segment is a separate 5-point rectangle cut-out, wound as stock's perforations; segments never touch, because overlapping cut-outs fill back in |

All numbered records have the same shape: 8 rectangles (the most any number to 16 needs), unlit ones as zero-area rectangles at the glyph centre. Blob 1,260 bytes, 105 points. The digits stay inside the canister, clear of the perforation columns (checked numerically).

## The failure found and fixed

First version: records sized to the number. Slots 7, 8, 12, 13 and 15 (80, 100, 110 points) drew nothing in the film row and left marks at the panel's top-left; slots with 85, 90, 95 and 105 points rendered. Placement was ruled out (every run places all sixteen blobs identically). With every record padded to 105 points, all sixteen render. The renderer's rule is **UNKNOWN**; that it depends on the record's shape is INFERRED. First-version runs are kept in `reports/custom-run/killed-m11/ic16-v1/`.

## Result (VERIFIED THROUGH EMULATION)

| Surface | Distinct among 16 | Readable at the panel's 720 × 480 |
|---|---|---|
| Shooting information | 16 | Yes |
| Menu film row | 16 | Yes |
| Film picker | 16 | Yes |
| Q menu | 16 | **Marginal**: drawn smaller and bolder; 5/6 and 8/9 close; two-digit numbers cramped |
| EDIT/SAVE list | 16 | Yes |
| Custom slot page | 16 | Yes |
| SELECT list | 16 | Yes |

No clipping or overlap with stock elements was seen; backgrounds outside the icon regions were identical across slots (the region measurement found only the icon areas differing, plus the picker's scroll).

## Status

Distinct on every surface, but the Q tile's readability is not good enough to call gate 3 passed. A Q-specific design (fewer, wider segments, or slot letters) would be the next step. Official icons for stock and added films are unchanged.
