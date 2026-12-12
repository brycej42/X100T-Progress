# X100T M76: Q menu IMAGE SIZE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only.

**Status: the M75 discrepancy is fixed.** The Q menu's IMAGE SIZE tile now:
- shows the active added ratio;
- cycles through every choice;
- selects each choice with the same geometry, Exif and persistence as the shooting menu.

## The discrepancy (M75)

Stock's Q menu does not use the shooting menu's IMAGE SIZE picker (node 0xa90934, which M75 extended). It has its own picker, node 0xaa35f4:
- same setting (0x184) and stock keys;
- glyph records 0xff000a23…

M75 left that node stock, so with 65:24 active:
- Q showed `L 3:2`;
- Q cycled only the nine stock choices (`reports/m76-prov/m75-qn-keep-sheet.png`).

A third node names setting 0x184: 0xaa4dbc. It shares the shooting menu's stock tables, word0 0x7d. It is left stock because no per-slot aspect is stored (custom slots keep stock's 3:2/16:9/1:1 keys).

## Fix

`size_q_choices` (`src/x100t_dev/fx_menu.py`) gives node 0xaa35f4 the same added keys, in the same order, as the shooting picker.

Each added record is that size's 3:2 record with:
- no glyph;
- a text label as its first element, in the shooting picker's text role (as M72's Q tone labels);
- the second element 0.

Before changing the node, the build checks that its setting, its nine stock children, its record count and terminator, and its glyph records are stock's. It refuses otherwise.

Commits already go through stock's key switch 0x10835d0, which M75 hooks (`x100t_shape_aspect_of` → `x100t_shape_chosen`). The tile's current key comes from `x100t_shape_key`. So the picker needed only its children and records.

## Display attempts

Each attempt is kept under its own plan and runs.

| Plan | Record | Result |
|---|---|---|
| plan-q | 3:2 glyph kept, label in the second element | label drawn over the 3:2 badge (`reports/m76-prov/q-show-sheet.png`) |
| plan-q2 | no glyph, label in the second element | label starts mid-tile and is clipped (`q2-cycle-tiles.png`) |
| plan-q3 | no glyph, label first, `L 65:24` | 4:3 and 5:4 fit; `L 65:24` loses its last digit (`q3-cycle-tiles.png`) |
| **plan-q4** | no glyph, label first, no space: `L65:24` | every label fits (`q4-cycle-tiles.png`) |

The stock choices keep stock's glyph tiles (`L 3:2` badge etc.). The added ones show text tiles: `L65:24`, `L4:3`, `L5:4`, and the M and S equivalents.

## Validation (plan-q4, native keys only)

Runs are `m76-q4-*`, summarized by `reports/m75_tools/summarize.py` in `reports/m76-prov/q4-summary.jsonl`. "Dial" means command-dial detents on the Q tile.

| Run | Path | Ratio after | JPEG | Exif |
|---|---|---|---|---|
| show-L6524 | 65:24 set in the shooting menu, Q opened and closed | 1 (kept) | 4896×1808 | consistent |
| pick-L6524 | dial +3 | 1 | 4896×1808 | consistent |
| pick-M54 | dial +11 | 3 | 2880×2304 | consistent |
| pick-S43-left | dial −2 (wraps) | 2 | 2224×1664 | consistent |
| 6524-to-32 | 65:24 set, dial −3 | 0 | 4896×3264 | consistent |
| cycle-right / cycle-left | dial ±18 | 0 (back at L 3:2) | 4896×3264 | consistent |
| back | dial +3, then BACK | 1 | 4896×1808 | consistent |
| persist-S6524 | dial −3, power cycle | 1 before and after | 2496×920 (both shots) | consistent |

In every run, metadata mismatches are 0.

The cycle tiles show all 18 choices in menu order (`reports/m76-prov/q4-cycle-tiles.png`):
- L 3:2, 16:9, 1:1, 65:24, 4:3, 5:4;
- M (the same six);
- S (the same six);
- then L 3:2 again.

Opening Q with 65:24 active shows `L65:24` and leaves the ratio unchanged: Q never converts an added aspect by opening. Choosing 3:2 in Q turns the added ratio off (6524-to-32), so 65:24 never stays active while 3:2 is chosen.

**BACK.** It keeps the value the dial reached; this is stock's Q behavior for every tile, since the Q dial commits per detent.

M76's further ratios extend this picker the same way, to 27 choices (X100T_M76_ADDITIONAL_ASPECTS.md). On the final build (plan-final), Q shows `L2.35`, `M2.35` and `S2.35` for 2.35:1, because `L2.35:1` was clipped. A Q cycle and a Q-opened check there confirm every label and the kept value.

## Default build

| Build | Image bytes |
|---|---|
| plan-oz | 303,012 |
| plan-q4 | 303,012 (sha256 of plan.bin a6092a1c…26ca), with two more install rows (Q children and records) |

Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
