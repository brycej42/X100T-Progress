# X100T M75: framing guidelines and the 65:24 boundary (Track D)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Bounded investigation, static analysis only. **Status: not implemented.**
- No native live-view boundary shows the 65:24, 4:3 or 5:4 frame.
- Live view and the LCD show stock's full 3:2 view for the added choices.
- Nothing was drawn host-side, and no saved JPEG pixel was changed to imitate a framing effect.
- No OVF claim is made.

## What is known

**Stock contract** (from M65, `X100T_M65_FRAMING.md`):
- FRAMING GUIDELINE is setting 0xe2, stored at `0xc97ae4 + 0x1710 × set + 0xcd`.
- Apply (0x1084c08) posts event 0x50.
- No live-view routine read the stored byte, and the consumer of event 0x50 was not found.

**The reference architecture:** the X70 framing library (the private upstream repository `lib/framing/display.c` (private source), read only, used as reference and not copied) draws guides and masks:
- through `overlay_draw_canvas_packet` (X70 0x19cb9bc), with 92-byte canvas packets;
- from three descriptor-update routines (X70 0x1a3f894, 0x1a40d58, 0x1a4221c), hooked at their callers;
- centering the live-view scale through `display_apply_scale_layout` (X70 0x968358, called from `s53c_apply_display_buffers` 0x120a3f8).

**X100T matches** (`reports/m75_tools/match_geometry.py`, unique byte-pattern matches, output `reports/m75-prov/match/geometry-d.json`):

| X70 routine | X100T match | Note |
|---|---|---|
| `display_apply_scale_layout` 0x968358 | **0x96b078** | unique at 6-16 word windows |
| `s53c_apply_display_buffers` 0x120a3f8 | **0x1204fd8** | unique at 6-16 word windows |
| `overlay_set_dimensions` 0x19cc4a0 | **0x19ac448** | unique at 6-12 word windows |
| `overlay_draw_canvas_packet` 0x19cb9bc | none | no window of 6 or more words matches |
| descriptor-update pair routines (3) | none | the 6-word window hits 5 unrelated places; 8+ words, none |

## Why it stops here

**A boundary in live view needs both:**
- the X100T's overlay drawing primitive, which is unmatched;
- the place where the live-view overlay is built for each frame, which is unknown on the X100T, as is the consumer of event 0x50.

**What finishing would take:** locating the X100T's canvas-packet routine by its data references (the 92-byte packet and its resource IDs), not by byte matching. That is a separate investigation.

**Why no placeholder:** a guide drawn from a guessed routine would be unverified UI, so none was added.

**GOLDEN RATIO and the other X70 guides** stay not implemented, as in M65.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
