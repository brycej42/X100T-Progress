# X100T M83 — Native framing (Track G)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: **PARTIAL**. B-15 is narrowed, not resolved. Located and exercised natively: the X100T
overlay drawing primitive and the per-frame grid callers. No live-view boundary is drawn for any added ratio
(65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6) on the LCD or EVF. **OVF: no claim**; the OVF was not exercised. No
full-resolution buffer was allocated. No saved JPEG pixel was changed to imitate framing.

## 1. Why M75 found no match

M75 matched X70 routines by byte windows and found no X100T `overlay_draw_canvas_packet` and no descriptor-update
routine. Upstream's X100T drive renderer (a private upstream change, `lib/drive-modes/exr2/render_x100t.c` (private source), read only) shows
why. The X100T builds its draw packets **on the stack, 0x70 bytes each**: resource, kind, position, size, limits,
alignment, clip, repeat, flags and three RGBA colors. The X70 uses 92-byte static packets, so the callers' code
differs.

## 2. Upstream identification (read only)

From `research/x100t-mod-symbol-review.md` (blob 7d1425d1) and `firmwares/x100t-111/mod-symbols.tsv` (private source) at a private upstream change:

| X70 | X100T | Tier | Basis |
|---|---|---|---|
| `overlay_draw_canvas_packet` 0x19cb9bc | **0x19aba94** (overlay48) | call-site | only shape match (0.70, next 0.21); 36 of 36 direct calls with all 12 callees in order |
| grid body, landscape 0x1a3f894 | **0x1aa4f78** | call-site | callee fingerprint; behavior trace |
| grid body, portrait 0x1a40d58 | **0x1aa6d94** | call-site | same |
| grid body, wide 0x1a4221c | **0x1aa8bb0** | call-site | same |
| `ov48b_states33_to37_draw_variant2` 0x1b2be9c (REC caller) | **0x1c5a3c4** | trace | REC at every display level, MF, Q, MENU |
| `ov48b_state_switch_draw` 0x1b2e1cc (half-press) | **0x1c5f964** | trace | added during half-press |

M75's three byte matches (0x96b078, 0x1204fd8, 0x19ac448) are in the same table, identical.

## 3. Native confirmation (m83-probe-grid-calls)

Stock firmware (the run's `--control`), M59's route to SET-UP > SCREEN SET-UP > FRAMING GUIDELINE, then REC with
four DISP/BACK levels and a half-press. Call points: 0x1aa4f78, 0x1aa6d94, 0x1aa8bb0, 0x19aba94, 0x1c5a3c4,
0x1c5f964, 0x19ac3ec. From `reports/custom-run/m83-probe-grid-calls/run.json`:

* `0x1c5a3c4` ran 6 times and `0x1c5f964` 8 times, each called from 0x19b4210.
* The wide grid body `0x1aa8bb0` ran 6 times from 0x1c5a8c8 (inside the REC caller) and 8 times from 0x1c60d04
  (inside the half-press caller), each with r2 = 1. The landscape and portrait bodies did not run.
* `0x19aba94` ran from 164 distinct return addresses across overlay48 (0x1aba224 … 0x1c604ec), each up to 21 times. The X100T REC
  overlay draws through this primitive.
* `0x19ac3ec` (`overlay_set_dimensions` family) calls include lr 0x1c5a3e4 and 0x1c5a930, inside the REC caller.
  M59's run `m59-f-grid-calls` already recorded the same lr values.

Screens drive-27 … drive-41: the stock REC overlay (status icons, AF frame) is visible. A column and row scan for
straight lines away from the chart's patch edges finds only the AF frame (x 322–396, y 202) and the status bar. **No
guideline line is visible**, so the grid body runs without drawing a visible grid in these display levels. Why is
unknown: the r2 argument, the display level, or a later draw stage.

## 4. What remains for a native boundary

* **Draw:** a 0x70-byte packet to 0x19aba94 from a hook on the REC caller's call to the wide body (0x1c5a8c8) and the
  half-press caller (0x1c60d04). Upstream fills with resource 0xff000919 (kind 5, attribute 0x12, opacity 50).
* **Missing:** why the stock grid is not visible in these runs; the five unpaired X100T caller families (0x1c10774…,
  0x1c4ed74…, 0x1c62424…, 0x1c66a78…, 0x1c69760…: portrait rotation, viewfinder variants, movie); and the EVF and OVF
  paths. Upstream reports GRID 9 drawn in REC on its emulator build. Our run shows the calls but not the lines.
* B-15's unblock condition is updated: draw primitive and per-frame callers located (upstream static, M83 native
  calls); visible guide drawing not yet reproduced.

## 5. Ratios

65:24, 4:3, 5:4, 17:6, 2.35:1 and 7:6: **no** native boundary in M83, on any display. Capture geometry stays as M75
(the saved images have the chosen ratio).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
