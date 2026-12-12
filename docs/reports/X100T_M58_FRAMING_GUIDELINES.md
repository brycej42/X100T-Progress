# X100T M58 — Framing guidelines (investigation; nothing implemented)

**Status:** FRAMING GUIDELINE stays **NOT IMPLEMENTED** (inventory unchanged).

The M58 rule is: add guides only where the stock overlay path is established. On X100T it is not established yet. This file records what is known, what is missing, and the next step.

## The definition

From FujiMod's manual (`shape-aspect`, read 2026-12-04; see `X100T_M58_UPSTREAM_RECONCILIATION.md`), in order:

1. NONE: hides the guide but keeps its type.
2. GRID 9.
3. GRID 24.
4. HD FRAMING.
5. GOLDEN RATIO.
6. GOLDEN SPIRAL - BOTTOM LEFT.
7. GOLDEN SPIRAL - BOTTOM RIGHT.
8. GOLDEN SPIRAL - TOP LEFT.
9. GOLDEN SPIRAL - TOP RIGHT.
10. DYNAMIC SYMMETRY.

Further points:

- The guides follow the selected image bounds and aspect ratio.
- The control appears under SHOOTING MENU > SHAPE & ASPECT and SET-UP > SCREEN SET-UP.
- FujiMod's framing-guideline README, read at M58's start, also puts it on Fn and Q.

## Stock X100T 1.11: what is established

All addresses are from the stock image (`stock_image.load('x100t-111')`), read only, cross-checked against `firmware/x100t/1.11/facts.json` (the bring-up symbol resolution).

| Item | X100T | Grade in facts | Read at M58 |
|---|---|---|---|
| Guideline picker node | `0xa91b44` | semantic-data | Words: group 0x51, setting **0xe2**, kind 6, parent 0xaae900, children 0xaa94f0, records 0xa9cb50 |
| Picker children (stored keys, in list order) | 0, 3, 1 | — | Three choices; the records carry text IDs 0xa19/0xa1c, 0xa1b/0xa1e, 0xa1a/0xa1d. The stock picker shows GRID 9, GRID 24, HD FRAMING. A screenshot is still owed; the key-to-label pairing is by list order only |
| Picker slot | `0xaada50` | semantic-data | — |
| Current value of a setting | `ui_setting_current_value` 0x108bc04 | call-site | — |
| Overlay state | `ov48_ui` 0xc9671c | literal-identical | — |

## What is not established

| FujiMod requirement | X100T | Consequence |
|---|---|---|
| `overlay_draw_canvas_packet`, the call that draws the guide | **unresolved** (0 candidates) | No known way to draw a new guide on X100T |
| `ov48_descriptor_setting_enabled` | **unresolved** | Where the overlay decides whether to draw a guide is unknown |
| `overlay_parameterf7ec` | **unresolved**: 3 equally good candidates | Ambiguous; needs disambiguation by trace |
| `ui_apply_setting` | **unresolved** | — |
| Live-view overlay in the emulator | The emulator renders the panel, and the menus are verified there. Whether the REC live-view overlay layer is rendered with stock's grid was **not exercised** in M58 | — |

**Decision:**

- No guide is added.
- No choice is appended to the 0xe2 picker. A choice that draws nothing would be a placeholder control, which is not allowed.
- The JPEG and RAW are unaffected by any of this: stock guides are display-only.

## Next step (bounded, read only)

1. **Stock grid run.** Boot, set FRAMING GUIDELINE to each stock choice through native keys, and show the REC view (`SHOW`). This records:
   - whether the emulator draws stock's grid;
   - which overlay calls run, using `CALLS:` at the three `overlay_parameterf7ec` candidates and the overlay draw routines already resolved (`overlay_draw_grid_resource` 0x19aaab0, `overlay_fill_grid_cell_box` 0x19a9870).
2. **Find the draw path.** If stock's grid is drawn, follow its calls to the canvas draw routine and resolve `overlay_draw_canvas_packet` for X100T.
3. **Only then** add GOLDEN RATIO, the four GOLDEN SPIRAL orientations and DYNAMIC SYMMETRY:
   - as choices appended to node 0xa91b44, the same way M46–M57 extend stock lists;
   - drawn through that same path, clipped to the saved window (`saved_window`);
   - with a JPEG/RAW byte-identity check against guide-off runs.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
