# X100T M59: native framing foundations

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles. FujiMod's framing and SHAPE & ASPECT definitions are Jake Teton-Landis's (fujimod.com/docs/manual/shape-aspect/, read only). The X100F method is from justjake/fujimod#998 and `x100f-xpan-mod`, used as a model only. None of their addresses, sizes or code are used.*

2026-12-05. **Status: nothing implemented.** FRAMING GUIDELINE and ASPECT RATIO stay NOT IMPLEMENTED; the inventory is unchanged.

**Why:** M59 established more of the selection path and ruled out the expected draw path in REC. Even so, no route that draws a stock guide in the emulator was found, so a new guide (golden ratio or 65:24) would have no proven drawing or clearing path. Adding a choice that draws nothing would be a placeholder control, and that is not allowed.

All runs are in the approved environment (`--control`: stock firmware, no patches, Japanese menus), `reports/custom-run/m59-f-*`.

## 1. Guideline selection (established)

| Item | X100T 1.11 | Evidence |
|---|---|---|
| Menu route | SET-UP 2 > SCREEN SET-UP (表示設定, 3rd row) > FRAMING GUIDELINE (フレーミングガイド), row 9 of 12 | `m59-f-setup23`, `m59-f-screen-setup` (panel captures; the 12 rows are listed below) |
| Picker | node 0xa91b44, setting **0xe2**, three choices in list order GRID 9 (key 0), GRID 24 (key 3), HD FRAMING (key 1) | M58 static; M59 picker run |
| Post | moving the picker cursor posts the value live: `post_setting` 0x106ed4c, lr 0x100d568, r0 = 0xe2, r1 = key (r1 = 3 for GRID 24) | `m59-f-trace-pick` call log |
| Read | the menu reads 0xe2 through `ui_setting_current_value` 0x108bc04 at lr 0x108f8b4 | `m59-f-trace-value` |
| Second node | 0xa90f00 also carries 0xe2 (group 1, kind 7, parent 0xaadd4c). Its parent lists many settings (0x189, 0x1a6, 0xde, …): an Fn/Q-style list, not a display gate | static read of node words |

SCREEN SET-UP rows, in order (captured): IMAGE DISP., EVF AUTOROTATE DISPLAYS, PREVIEW EXP. IN MANUAL MODE, LCD SUNLIGHT MODE, EVF BRIGHTNESS, EVF COLOR, LCD BRIGHTNESS, LCD COLOR, PREVIEW PIC. EFFECT, FRAMING GUIDELINE, AUTOROTATE PB, FOCUS SCALE UNITS. **There is no DISP. CUSTOM SETTING row** on any SET-UP page captured (SET-UP 1–3, `m59-f-setup23`, `m59-f-setup2-rows`).

## 2. Guideline drawing and clearing in REC (not established)

| Run | What it did | Result |
|---|---|---|
| `m59-f-trace-value` | REC, `CALLS:108bc04` through all four DISP modes | 0xe2 is **never read** in REC; REC reads settings **0xde and 0xdf** (lr 0xf5ac94) |
| `m59-f-trace-pick` | GRID 24 chosen in the picker, then REC through four DISP modes | no guide in any panel capture |
| `m59-f-evf` | `EVF_OVF` toggled three times, `CALLS:108bc04` | only 0xde/0xdf reads |
| **`m59-f-grid-calls`** | GRID 24 chosen; `CALLS:` on the seven resolved overlay48 grid routines (0x19aaab0 draw grid resource, 0x19aa858 draw with mode, 0x19e2038 fill rectangle, 0x19e2464 fill palette box, 0x19ac3ec select geometry rotation, 0x19e0868 set grid text, 0x19e1fbc apply grid palette) through four DISP modes and two EVF/OVF toggles | **none of the six draw, fill, text or palette routines ran.** Only 0x19ac3ec ran (94 calls from six sites: lr 0x1c5b490, 0x1c5b898, 0x1c309cc, 0x1c41c10, 0x1c5a3e4, 0x1c5a930). No guide in any capture |

What the captures show (`m59-f-grid-calls/drive-*-panel.png`):

- the standard display, with date and time;
- the no-information display;
- the information screen;
- the standard display again;
- after each EVF/OVF toggle, live view with **no overlay at all** on the captured panel.

**Readings:**

- In the emulator, choosing a stock guide does not lead stock REC to read the choice or to run the resolved grid routines.
- **Hypotheses, not verified:**
  - the guide is gated by a display-mode condition not yet reached, possibly through settings 0xde/0xdf;
  - or the guide is drawn on a layer or output the emulator does not render. After an EVF/OVF toggle the overlay leaves the captured panel, which suggests a second output exists that the harness does not capture;
  - or the resolved "grid" symbols (matched from X70 by call sites) are not the X100T guide's drawing routines. X70's canvas primitive `overlay_draw_canvas_packet` has no X100T match: the best was 6 of 60 masked words across 0x1980000–0x1c80000.
- Next step: identify settings 0xde and 0xdf from their menu nodes; trace the overlay calls under the 0xf5ac94 reader; capture the second output if the emulator exposes one.

## 3. LCD and EVF overlay ownership

- **LCD:** verified. The REC overlay (stock OSD) is drawn on the panel output the harness captures (`scanout` / `scanout_main` of the same panel).
- **EVF:** not established. The approved harness captures one panel. After an EVF/OVF toggle the OSD leaves it, so the EVF's overlay owner is not observed.
- **OVF bright-frame:** not modeled. The OVF is optical; the bright-frame is drawn by a separate display in the finder. No such output exists in the approved emulator, and none was found in upstream's X100T construction (static).

## 4. Crops, sizes and geometry

| Item | X100T status after M59 |
|---|---|
| Live-view crop | Open. 16:9 and 1:1 live-view framing was not traced in M59 |
| Still crop and resize | Partly known (M58): all nine stock sizes are encoded from the 4896 × 3264 plane through the request's window; the per-shot output words are request + 0xa0/+0xa4 |
| L/M/S tables | Open. Size Fn picker 0xaa4dbc stores keys 1, 2, 3, 5, 6, 7, 9, 10, 11 (M58); the tables the capture path reads are not located |
| Encoder validation | Open. The emulator encoder accepts any width that fits capacity, so a firmware-side size check would only show as a firmware branch, and none was traced |
| RAW preview geometry | RAF preview width 1920 (M44); other preview sizes open |
| Playback and metadata dimensions | Stock 4896 × 3264 L 3:2 JPEG and EXIF verified (`m59-q-stock-jpeg`); crop-specific playback and metadata not exercised |

**65:24 XPan and golden ratio:** not started. A 65:24 crop needs the size tables, the encoder check, preview geometry, face-detection arithmetic, and playback and EXIF dimensions. Of these, only the encoder window is known. A golden-ratio guide needs the draw path in §2.

## 5. Stock behavior preserved

No firmware word, menu list or setting was changed in M59. The stock choices (GRID 9, GRID 24, HD FRAMING; the nine image sizes) are as shipped.

NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
