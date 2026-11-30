# X100T milestone 12: icon visual qualification

*FujiMod and its custom-icon method by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Emulator renders of the sixteen-film build (`X100T_FILM_CARDS=16`, icon style `blocks`). Renderer: `reports/m12_q_render.py`; measurement: `reports/m12_surfaces.py`. Design and renderer findings: `X100T_M12_Q_MENU_ICON_RESEARCH.md`.

**Visual verdict for gate 4: APPROVED (human visual review).** Bryce Joles reviewed the Q-menu comparison on 2026-11-11 and approved the block numerals as sufficiently readable, including 5/6, 8/9 and 15/16; slots 1–4 keep their original icons. The measurements below show every icon distinct on every surface; the readability judgment is Bryce's, not derived from them.

## Runs (VERIFIED THROUGH EMULATION)

| Run | What | Execution |
|---|---|---|
| `reports/m12-icons/q-segments` | Q tile, films 24–39, milestone 11 seven-segment numerals | One boot; checkpoint after install, restored before each film |
| `reports/m12-icons/q-blocks` | Same with 3 × 5 block numerals | Same |
| `reports/m12-icons/surfaces-blocks` | All seven surfaces, films 24–39, block numerals (`film_surfaces.script`) | Same; `render.json` card mask `0xffff`, image 270,048 bytes, no failure |

Each film is shown from the same restored state, so differences between films are the icons alone.

## Sheets to review (actual size and enlarged)

| File | Content |
|---|---|
| `reports/m12-icons/q-compare-native.png` | Q tile at panel pixels: top row segments, bottom row blocks, 1–16 |
| `reports/m12-icons/q-compare-x3.png` | The same, ×3 nearest neighbor |
| `reports/m12-icons/surfaces-blocks/surfaces-native.png` | Rows films 24–39 (icons 1–16); columns shooting info, menu film row, film picker (whole list, reduced), Q tile, EDIT/SAVE list, custom slot page, SELECT list; panel pixels |
| `reports/m12-icons/surfaces-blocks/surfaces-x4.png` | Same, ×4 |
| `reports/m12-icons/surfaces-blocks/vNN/drive-*-panel.png` | Full 720 × 480 panel frames, per film and surface |

## Distinctness per surface (`surfaces-blocks/surfaces.json`)

Boxes were re-derived this milestone: milestone 11's boxes were measured for the narrower seven-segment numerals and cut off the leading digit of the wider block numerals (the icons themselves were whole; checked on the full panels). Each box is now the bounding box, padded 2 px, of the pixels where any film differs from film 24 near the milestone 11 box.

| Surface | Box (x0, y0, x1, y1) | Distinct of 16 | Closest pair | Differing px (strong > 64) |
|---|---|---|---|---|
| Shooting information | 616, 328, 655, 347 | 16 | 15/16 | 20 (10) |
| Menu film row | 660, 325, 688, 347 | 16 | 5/6 | 20 (12) |
| Film picker (whole list) | 226, 0, 585, 480 | 16 | 6/7 | 1,083 (853) |
| Q tile | 606, 176, 653, 208 | 16 | 5/6 | 49 (30) |
| EDIT/SAVE list | 591, 55, 620, 77 | 16 | 5/6 | 25 (15) |
| Custom slot page | 618, 253, 647, 275 | 16 | 15/16 | 16 (12) |
| SELECT list | 591, 55, 620, 77 | 16 | 5/6 | 25 (15) |

Pairs are named by icon number (film value − 23). The closest pairs are always the ones whose block forms differ by one cell (5/6, 15/16): one solid block of the canister color. On the small surfaces (icons about 18–22 px tall), that cell is 3–4 px square.

## Difficult comparisons

| Pair | Block difference | Q tile px (strong) |
|---|---|---|
| 5/6 | 6 has the lower-left cell | 49 (30) |
| 8/9 | 8 has the lower-left cell | 49 (30) |
| 6/8 | 8 has the upper-right column | measured within the 16-way table |
| 15/16 | as 5/6 | 49 (35) |
| 10–16 | two digits; the leading 1 is a narrow column with a base | ≥ 98 (65) |

Segments (A) against blocks (B) on the Q tile: `X100T_M12_Q_MENU_ICON_RESEARCH.md`. In A the 5/6 distinction is a 1 px line; in B it is a whole 7 × 7 px block.

## Compatibility of 1–4

Slots 1–4 keep their milestone 10 numerals byte for byte (`tests/test_card_film_icons.py::test_slots_one_to_four_keep_their_milestone_10_numerals`, static); rows 1–4 of the sheets show them unchanged.

## Observations for the reviewer

- In two-digit icons on the shooting-information strip, the digits nearly touch the canister's perforations; they stay inside the outline (static test `test_segments_are_disjoint_cut_outs_inside_the_canister`).
- Rendering is anti-aliased by the emulator's rasterizer; whether the camera's renderer smooths the same way is UNKNOWN. Edge softness on hardware may differ.
- No physical display was used. Panel gamma and size on the camera are not modeled.
