# X100T M74 — stock multi-frame capture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track B. Experimental build 4, X100T 1.11. Stage A is stock; stage G is the M73 plan-f (`reports/m73-prov/plan-f`, image `d47511d1…58bb`) through the approved installer path. **Status:**

| Mode | Status |
|---|---|
| Single | Verified |
| CONTINUOUS LOW / HIGH | Verified as genuine native bursts from one held press; HIGH's higher rate is not reproduced by the emulator |
| FILM SIMULATION BKT | Verified with declared face results (X100T_M74_FILM_BRACKETING.md) |

Every capture is one native press. No repeated shutter presses are represented as continuous shooting.

## Method

* **Runs:** `reports/m74_tools/runs.py`, groups `drive`, `rate`, `fbkt` and `burstfx`, in `m59-experimental/m60/qual74`.
* **Scene:** `m70-tone`, manual exposure 1/500 s at f/8 (`M500`), **manual focus** (`S:focus_mode_selector:M`), FINE.
* **Why manual focus:** in AF-S the lens is still moving at the exposure latch, so guest timing changes the photograph (X100T_M74_RAW_INTEGRITY.md).
* **DRIVE rows**, from the DRIVE button (`m74-x-drive`):

  | Row | Mode |
  |---|---|
  | 0 | STILL IMAGE |
  | 1 | CONTINUOUS (LOW / HIGH by LEFT / RIGHT) |
  | 2 | AE BKT |
  | 3 | ISO BKT |
  | 4 | FILM SIMULATION BKT |
  | 5 | WHITE BALANCE BKT |
  | 6 | DYNAMIC RANGE BKT |
  | 7 | MULTIPLE EXPOSURE |
  | 8 | MOTION PANORAMA |

* **Bursts:** one `P:shutter_button:full:N`, a full press held for N million instructions, then `UNTILJPG` and a card snapshot.
* **Frame evidence:** `reports/m74_tools/frames.py` records the maker-note FilmMode (0x1401), the sequence tag (0x1101) and pixels against named single shots. Outputs are in `reports/m74-prov/multi/`.

## Results

| Run | Mode | Frames | Result |
|---|---|---|---|
| `m74-d-a-single` / `m74-d-g-single` | Single | 1 / 1 | stock and plan-f pixel-identical (neutral settings) |
| `m74-d-a-cl` / `m74-d-g-cl` | CONTINUOUS LOW, 200 M held | 17 / 16 | every frame pixel-identical to the single shot (static scene, still lens) |
| `m74-d-a-ch` / `m74-d-g-ch` | CONTINUOUS HIGH, 200 M held | 17 / 17 | as above |
| `m74-r-*-{cl,ch}-50` | 50 M held | 3 each (stock and plan-f) | — |
| `m74-r-*-{cl,ch}-20` | 20 M held | 0 (plan-f CH: 1) | the press ended before a frame was committed |
| `m74-f-{a,g}-fbkt` | FILM SIMULATION BKT | 3 / 3 | FilmMode 0x0, 0x200, 0x120; tags 1, 2, 3; each frame pixel-identical to the single shot of its film |

**Rate (`reports/m74-prov/multi/burst-seconds.txt`).** Frames per EXIF second:

| Run | Frames per second, in order |
|---|---|
| CL | 3, 3, 3, 2, 3, 3 |
| CH | 2, 2, 3, 3, 3, 2, 2 |

Both modes run at about **3 frames per second of camera time** in the emulator. The X100T's HIGH setting is nominally faster. The emulator reproduces the native mode selection and the burst, but not the HIGH rate. The bottleneck was not traced, so **CH's rate is not claimed**.

**Burst depth.** 200 M-instruction presses ended at 16–17 frames in both modes. The stopping condition (buffer, press length in camera time, or card estimate) was not isolated, so no camera burst limit is claimed.

## Acquisition, development and JPEG counts

The per-frame counts come from the files and their maker notes:

* CL and CH write one JPEG per frame and keep advancing the frame counter.
* FILM SIMULATION BKT writes three JPEGs from one press, with sequence tags 1–3, and three different developments (FilmMode per frame).

Sensor readouts per bracket were not counted from the sensor device: its `DEV:` kinds return no values. "One exposure, three developments" is therefore expected from stock's design (X100T_BRACKET_REPORT.md) but not shown.

## Settings during bursts

| Run | Setting | Result |
|---|---|---|
| `m74-b-g-ch-hl+1.5` | HIGHLIGHT +1.5 in a CH burst | see X100T_M74_BURST_EFFECTS.md |
| `m73-m-cl-hl+1.5` (M73) | HIGHLIGHT +1.5 in a CL burst | every frame equaled the single +1.5 shot |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
