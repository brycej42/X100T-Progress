# X100T M58 — Aspect ratios, surround view and desqueeze (investigation; nothing implemented)

**Status:** ASPECT RATIO, and SURROUND VIEW / DESQUEEZE / DESQUEEZE JPEG, stay **NOT IMPLEMENTED** (inventory unchanged).

M58's rule is: establish the crop and encoder paths before any change, otherwise defer. Both paths are only partly established, so everything is deferred. This file records the definition, what X100T stock does today, what is known about the paths, what is missing, and the bounded next steps.

## The definition

FujiMod `shape-aspect` (read 2026-12-04):

| Item | Definition |
|---|---|
| ASPECT RATIO | 17:6, 65:24, 2.35:1, 16:9, 3:2 (the full sensor, uncropped), 4:3, 5:4, 7:6, 1:1 |
| EDIT ASPECT RATIOS | up to eight custom ratios (ADD RATIO), and ratios can be hidden. How a ratio is entered is not documented |
| IMAGE SIZE | becomes maximum size only; the ratio is chosen in SHAPE & ASPECT |
| SURROUND VIEW | BLACK, SEMI-TRANSPARENT, LINE |
| DESQUEEZE | 1.25X, 1.33X, 1.50X, 1.60X, 1.80X, 2.00X |
| DESQUEEZE JPEG | ON/OFF |
| RAW CROP FILE | a separate RAW crop description (SET-UP > SAVE DATA SET-UP) |

The page is tagged X70.

## What stock X100T does today

### The IMAGE SIZE Fn picker

The node `0xaa4dbc` (facts: `ui_image_size_fn_picker_node`, semantic-data) holds:

| Field | Value |
|---|---|
| Setting | **0x184** |
| Group | 0x7d |
| Children | 0xab24bc |
| Records | 0xaa02c8 |

Its nine stored keys, in list order, are **1, 2, 3, 5, 6, 7, 9, 10, 11**: L 3:2, L 16:9, L 1:1, then M, then S.

**Hypothesis, not verified:** the code is size × 4 + ratio, with ratio 0 unused in every size. That ratio slot may be a 4:3 entry another body uses. Checking this needs the size table that the capture path reads (next steps).

### The other IMAGE SIZE pickers

The SHOOTING-menu picker and the Q picker are **unresolved** in the facts: zero exact references for `ui_image_size_picker_node`, `ui_image_size_q_children`, `ui_image_size_q_picker_node` and `ui_image_size_q_records`.

### Output sizes are known per shot

Since M54, each shot records the primary request's output words (`request + 0xa0` width, `+ 0xa4` height). The still pass keeps the centered window with that aspect (`saved_window`, `mod/x100t_still_effects.c`).

All nine stock sizes, including 16:9 and 1:1, are encoded from the 4896 × 3264 plane through that window. They are exercised in every M56–M58 size run (`m5x-*-size1…8`).

## The X100F methodology, item by item

Source: justjake/fujimod#998 and `x100f-xpan-mod` (GPL-2.0); see the reconciliation file. Its addresses, sizes and alignment are **not** used. Each item below is answered for X100T or marked open.

| Item | X100T status |
|---|---|
| L/M/S dimension tables | **Open.** Find them through the encoder request's width and height (known per shot) by tracing the writes to `request + 0xa0` (a `WATCH:` run on the request). Do not guess from byte patterns |
| JPEG encoder dimension restriction | **Open.** On X100F an unlisted size halts in a loop. On X100T, any such check would sit before submit (0x1cb553c); stock's three requests per shot are known (M58 trace). The emulator's encoder takes any width from register 0x110 that fits capacity, so the emulator would not show a hardware limit. Firmware checks would still show |
| Resizer stride and crop modes | **Partly known.** Stock 16:9 and 1:1 crop through the encoder's window (the request's channel words). New ratios need the crop parameters located |
| Face detection arithmetic | **Open.** A risk class: any new size must run to the card in the emulator with face detection active |
| Preview sizes | RAF preview width is 1920 (M44). Other preview sizes are open |
| Playback and EXIF | **Open.** `metadata_modes` 0x1cbbe20 and `metadata_raf_tags` 0x1cbb5e8 are resolved (literal-identical), so the EXIF and RAF tag writers can be read |
| Live-view crop bars, EVF | **Open.** The overlay drawing primitive is unresolved (see `X100T_M58_FRAMING_GUIDELINES.md`) |
| OVF bright frame and parallax | **Not verifiable here:** the emulator has no optical-finder model |

## What FujiMod's aspect-ratio mod needs, resolved for X100T

From `facts.json` `mod_requirements`:

| Resolved | Address | Grade |
|---|---|---|
| `ui_input_set_aspect` | 0x900e98 | same-code; **see the correction below** |
| `ui_input_settings` | 0xca2704 | literal |
| `ui_reconcile_record_setting_availability` | 0x9136d0 | call-site |
| `ui_reset_and_save_electronic_zoom_position` | 0x90bb4c | call-site |
| `ui_setting_value_passes_primary_flags` | 0x8b5328 | call-site |
| `metadata_modes` | 0x1cbbe20 | literal |
| `metadata_raf_tags` | 0x1cbb5e8 | literal |
| `output_state` | 0xca11a8 | literal |
| `raf_write_tag_records` | 0x1ca7998 | identical |
| `overlay_draw_grid_resource` | 0x19aaab0 | identical |
| `overlay_draw_bottom_resource_strip` | 0x19e6aac | identical |
| `overlay_lookup_width` | 0x19e2250 | call-site |
| `overlay_set_grid_text` | 0x19e0868 | identical |
| `overlay_category_matrix_value` | 0x19e7628 | call-site |
| `overlay_round_scaled_percentage` | 0x19e75c4 | identical |
| `ui_image_size_children` | 0xab24bc | — |
| `ui_image_size_records` | 0xaa02c8 | — |
| `ui_image_size_fn_picker_node` | 0xaa4dbc | — |

**Correction found during M58's ULTRAFINE work (static reading plus traces `m58-q-clamp-trace5`):** on X100T, 0x900e98 stores `ui_input_settings` (0xca2704) **+0x68**, the RAW mode (0 JPEG, 1 RAW, 2 RAW+JPEG). IMAGE QUALITY's key switch (0x1083664) calls it with those values, next to 0x900cd8 (+0x5c, JPEG quality). The same-code match to FujiMod's `ui_input_set_aspect` is a structural sibling (one of a family of identical input setters), not the aspect input. The X100T aspect input still has to be found by trace (step 1 below); 0x900e98 must not be used for it.

**Unresolved:**

- `ui_apply_setting`;
- `ui_save_aspect_input_code`;
- `ui_image_size_picker_node`;
- all three `ui_image_size_q_*`;
- surround-view, desqueeze and desqueeze-jpeg own no X100T-resolved symbols beyond those above.

## Decision

Nothing is changed:

- the crop path for new ratios is not established;
- the encoder's size acceptance is not established;
- the picker structure is only partly resolved: the Fn node is known, the SHOOTING and Q nodes are not.

The X100T interface stays stock: IMAGE SIZE keeps its nine L/M/S × 3:2/16:9/1:1 choices.

**SURROUND VIEW and DESQUEEZE** depend on a working ratio crop. SURROUND VIEW also needs the live-view overlay drawing that framing guidelines lack. Their blockers are the two above.

**DESQUEEZE on a fixed-lens camera:** the definition applies, but its use with an anamorphic adapter is a user matter. It is kept as a requirement, not dropped.

## Next steps (bounded, read only)

1. **Size table trace.** A `WATCH:` run over the primary request's output words while IMAGE SIZE changes through the nine choices. It finds the code that writes width and height, and with it the size table. That answers the size × 4 + ratio hypothesis.
2. **Encoder check.** Trace calls from the continuation 0x1cb57a4 to submit for any compare against a size list.
3. **Preview and EXIF.** Read the `metadata_modes` and RAF tag writers for where width, height and the ratio code are written.
4. **Prototype size.** Only after steps 1–3: one new ratio (2.35:1 at L, with height a multiple of the X100T's own established alignment), run to the card in the emulator with face detection on. Check playback and EXIF. RAW stays byte-identical.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
