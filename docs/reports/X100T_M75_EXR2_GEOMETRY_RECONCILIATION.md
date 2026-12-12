# X100T M75: EXR II geometry reconciliation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. No Deep Research and no network. the private upstream repository was read only, and nothing was copied into the mod.

**Index:** it grows from 29 to 33 assets (`X100T_EXR2_RESEARCH_INDEX.json` / `.md`). Pre-change copies are in `reports/m75-prov/pre-change/`.

**Compatibility matrix:** one row was reclassified and one added (`X100T_EXR2_COMPATIBILITY_MATRIX.md`).

## Matches made in M75

`reports/m75_tools/match_geometry.py` uses masked windows of 6, 8, 12 and 16 words, each taken from the X70 routine start. A window counts only when it hits exactly one place in the X70 image and one in the X100T image. Outputs are in `reports/m75-prov/match/`.

| X70 1.10 routine (decomp name) | X70 | X100T | Result |
|---|---|---|---|
| image_setup_descriptors | 0x1ccdd50 | 0x1cadd50 | unique at 12 and 16 words |
| stream_initialize_image | 0x1ccf310 | 0x1caf310 | unique at 12 and 16 words |
| record_prepare_capture_output | 0x116bcfc | 0x1167f24 | unique at 12 and 16 words |
| capture_build_metadata_blocks | 0x11c95c0 | 0x11c5430 | unique at 12 and 16 words |
| image_warp_build_parameters | 0x97b170 | 0x97ea1c | unique at 12 and 16 words |
| exif_select_ifd_table / exif_ifd_table_count | 0x1cccdb0 / 0x1ccce64 | 0x1cacdb0 / 0x1cace64 | bodies 0x20000 apart; only the table bases differ |
| display_apply_scale_layout | 0x968358 | 0x96b078 | unique at 6-16 words |
| s53c_apply_display_buffers | 0x120a3f8 | 0x1204fd8 | unique at 6-16 words |
| overlay_set_dimensions | 0x19cc4a0 | 0x19ac448 | unique at 6-12 words |
| overlay_draw_canvas_packet | 0x19cb9bc | none | no hit |
| descriptor-update pair routines (3) | 0x1a3f894, 0x1a40d58, 0x1a4221c | none | not unique at 6 words; no hit at 8 or more |

**How the matches were used:**
- Every X100T address was confirmed on the X100T itself: call sites, BL words checked against stock before install, and emulator runs.
- No address was installed because of the match alone.
- The encoder-window routines are the ones the M75 hooks call. Their runtime behavior on the X100T is verified (`X100T_M75_CROP_ARCHITECTURE.md`).

## Sources

| Source | Used for | Applicability |
|---|---|---|
| the private upstream repository `aspect-ratio` (private source) (Jake) | contract: an aspect is an encoder crop | reference only (already asset 16) |
| the private upstream repository `lib/framing` (private source), `framing-guideline`, `surround-view`, `desqueeze` | Track D and E contract | reference only; drawing routines unmatched (B-15) |
| X100F panoramic project | that a 65:24 capture is a ratio choice | architectural reference only; no code |

No other body's firmware was read. X100S, X-E2, X-E2S and X-T1 cells stay UNKNOWN: no bytes are available locally, and LFS pointers are not firmware.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
