# X100T M82 — Native framing (Track F)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: **DEFERRED**. Track F was conditional ("if time"). M82 spent its time on the primary
tracks: Thumb-2 qualification, playback activation, the SMOOTH SKIN native integration and the stock RAW behavior.
No framing code, run or claim was made in M82.

## State carried forward (blocker B-15, unchanged)

- The X100T's overlay drawing routine is still not located. The X70 framing library draws through
  `overlay_draw_canvas_packet` (X70 0x19cb9bc) from three descriptor-update routines, and none of them has an X100T
  byte match. `display_apply_scale_layout` (0x96b078), `s53c_apply_display_buffers` (0x1204fd8) and
  `overlay_set_dimensions` (0x19ac448) do match (X100T_M75_FRAMING_GUIDELINES.md). Event 0x50's consumer was not
  found (X100T_M65_FRAMING.md).
- B-15 blocks the FRAMING GUIDELINE, SURROUND VIEW / DESQUEEZE and the live-view boundary for the added IMAGE SIZE
  ratios (65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6). M82 changes none of it.

## For M83

Ranked in X100T_M82_HANDOFF.md.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
