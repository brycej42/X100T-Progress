# X100T M74 — native FILM SIMULATION BKT with added films

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track B. Experimental build 4, X100T 1.11, plan-f (`d47511d1…58bb`). **Status: VERIFIED in the emulator for all 20 films the plan-f bracket picker offers, with the emulator's declared empty face results (latency measured on X-E2S, not X100T).**

* Every bracket frame is pixel-identical to a single shot of the same film.
* Each frame carries its own FilmMode and sequence tag.
* The three frames of each bracket differ from one another.
* No code was added in M74. The picker extension is the existing film-menu adapter (`src/x100t_dev/film_menu.py`, `BRACKET_NODES`), first qualified on the earlier emulator in X100T_BRACKET_REPORT.md.

## Historical references, verified

| Prompt reference | M74 verification |
|---|---|
| Selected film 0x00B58BCC | Not used: bracketing reads the three bracket settings, not the selected film. The bracket report observed that the active film word stays on the selected film during a bracket. |
| Bracket fields 0x00B58BD4 / D8 / DC | Present in `film_menu.py` as the three conversion slots of settings 0x195, 0x196 and 0x197, each checked against stock's word before change. The picker rows follow them (`m74-x-bkt-list`). |
| Setters 0x0090326C / 0x009032DC / 0x0090334C | Named in X100T_BRACKET_REPORT.md as the three separate setters (per-mode layout). Not re-traced in M74; the behavior below depends only on the native menu. |
| Ordinary film setter 0x009031FC | Not exercised separately; single-shot references use the native SHOOTING MENU 1 FILM SIMULATION row. |

## Native path

* **Menu (`m74-x-tabs`, `m74-x-bkt`, `m74-x-bkt-list`).**
  * SHOOTING MENU 1 row 6 is FILM SIMULATION BKT, which opens FILM 1 / FILM 2 / FILM 3, each with a film picker.
  * Stock lists 11 films: the 6 color films, then MONOCHROME ×4 and SEPIA.
  * Plan-f lists 20: the 6 stock color films, then ETERNA, CLASSIC Neg., ETERNA BLEACH BYPASS, NOSTALGIC Neg., REALA ACE, ACROS ×4, MONOCHROME ×4 and SEPIA.
* **Drive (`m74-x-drive`).** DRIVE button, row 4, FILM SIMULATION BKT.
* **Capture.** One `SHOT`: a single full press, then release.

## Results

Runs `m74-f-*` and `m74-f2-*` in `m59-experimental/m60/qual74`, with face results and manual focus. Frame evidence is in `reports/m74-prov/multi/fbkt.json`, `fbkt2.json`, `fbkt-distinct.txt` and `fbkt2-distinct.txt`.

| Bracket (FILM 1 / 2 / 3) | Stage | Frames | FilmMode per frame | Max pixel difference to the single shot of each film | Pairwise max between frames |
|---|---|---|---|---|---|
| PROVIA / Velvia / ASTIA (default) | stock | 3 | 0x0, 0x200, 0x120 | 0, 0, 0 | 62, 48, 50 |
| PROVIA / Velvia / ASTIA | plan-f | 3 | same | 0, 0, 0 | same as stock |
| PROVIA / ETERNA / ACROS | plan-f | 3 | 0x0, 0xf100, 0xf106 | 0, 0, 0 | 64, 204, 147 |
| CLASSIC Neg. / ETERNA BLEACH BYPASS / REALA ACE | plan-f | 3 | 0xf101, 0xf102, 0xf104 | 0, 0, 0 | 82, 114, 115 |
| CLASSIC CHROME / PRO Neg. Hi / PRO Neg. Std | plan-f | 3 | 0x600, 0x501, 0x500 | 0, 0, 0 | 49, 36, 32 |
| NOSTALGIC Neg. / ACROS+Ye / ACROS+R | plan-f | 3 | 0xf103, 0xf107, 0xf108 | 0, 0, 0 | 227, 226, 44 |
| ACROS+G / MONOCHROME / MONOCHROME+Ye | plan-f | 3 | 0xf109, none, none | 0, 0, 0 | 50, 74, 33 |
| MONOCHROME+R / MONOCHROME+G / SEPIA | plan-f | 3 | none, none, none | 0, 0, 0 | 101, 95, 73 |

* **Sequence tag 0x1101** is 1, 2, 3 in every bracket.
* **Monochrome FilmMode.** Stock writes no FilmMode for its monochrome films, in the single shots and in the brackets alike.
* **Stock equals plan-f.** Plan-f's default bracket is pixel-identical to stock's.
* **Face results do not affect a single shot.** `m74-f-a-provia` vs `m74-f-a-single-noface` differ by 0.

So no frame is a relabeled copy, and none falls back to PROVIA. The six PROVIA-differing films are the evidence against substitution: each matches its own single shot, not PROVIA's.

## With settings

| Run | Setting | Result |
|---|---|---|
| `m74-b-g-fbkt-hl+1.5` | HIGHLIGHT +1.5; PROVIA / ETERNA / ACROS | each frame equals the single +1.5 shot of its film (0, 0, 0) |
| `m74-b-g-fbkt-chrome` | Color Chrome STRONG, FX Blue WEAK; PROVIA / ETERNA / ACROS | each frame equals the single shot of its film with the effect (0, 0, 0); ETERNA's effect is visible (41 against ETERNA without it); ACROS is unchanged by Color Chrome, as in its single shot |

## Across a power cycle

`m74-f3-fbkt-eterna-acros-cycle`: FILM 2 ETERNA and FILM 3 ACROS were chosen and DRIVE set to FILM SIMULATION BKT, then the camera was powered off through stock's sequence and back on. One press then gave three frames: 0x0, 0xf100 and 0xf106, each pixel-identical to its single shot (`reports/m74-prov/multi/fbkt-cycle.json`). The bracket slots and the drive mode both survive in stock's NAND.

## Before the correction

`m74-d-{a,g}-fbkt*` ran without face results and saved no frame in stock or plan-f. The run went 9.9 G ticks with the engine waiting on face detection, as the bracket report describes. This is an emulator capability, not a firmware or mod defect (X100T_M74_EMULATOR_CAPABILITIES.md).

## Not covered

* **Card films.** They are not offered in the bracket picker (plan-f lists the 20 above), and none was added. The prompt forbids exposing a film whose processing path is not established in the bracket.
* **The physical face detector's latency.** Unmeasured.
* **Sensor readouts per bracket.** Not counted (X100T_M74_MULTIFRAME_CAPTURE.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
