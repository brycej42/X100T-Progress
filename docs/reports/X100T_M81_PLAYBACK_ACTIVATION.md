# X100T M81 — default playback activation decision (§14)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Decision from the M81 emulator evidence. No camera.

**Decision: NOT ACTIVATED.** The playback hooks stay opt-in (`X100T_PLAYBACK=1`); the default build plays back exactly as M79 and M80 did. **Classification: PARTIAL.**

## Qualified in M81 (emulator)

| Operation | Evidence |
|---|---|
| RESIZE, all targets, all six added ratios at L, and M 65:24 | X100T_M81_NATIVE_RESIZE.md |
| CROP, centered three-step zoom, L 3:2 and L 65:24 | X100T_M81_NATIVE_CROP.md |
| Info display and quality icon of added sizes | M80, unchanged; seen again in `m81-mf-G-*` |
| Near-miss sizes not admitted | 4896×1816, 4896×1800, 3456×1288 (`m81-mf-{A,G}-near*`): every frame after boot identical between stock (stage A) and hooks (stage G) through playback, menu and the end of the run |
| Malformed files | truncated 65:24 JPEG with hooks: RESIZE → CANNOT EXECUTE with the damaged-file icon (`m81-mf2-G-trunc6524`), as stock rejects damaged files. A listed-size JPEG with 4 KB of entropy data zeroed is resized with hooks (`m81-mf2-G-zero6524`); stock does the same for the same damage in a 3:2 file (`m81-mf3-A-zero32` → 2496×1664). Stock rejection is not weakened. |
| Encoder halt kept for every unlisted size | `tests/test_m81_playback.py` (six near misses answer 0) |

## Why it stays off

* **RAW CONVERSION:** the hooks make it available for added sizes (stock greys it). It completes, but develops the full 3:2 sensor frame: the crop is not retained (X100T_M81_RAF_GEOMETRY.md §4). Offering an operation that silently drops the user's aspect is a behavior change that is not qualified.
* **CROP:** other zoom levels, box positions, M and S sources and the other four added ratios are unexercised.
* **Cold boot with hooks as default:** every stage-G run installs the hooks after boot from a plan; a default-on image booting with them from power-on was not run.
* **Camera:** none of this is camera evidence (B-01).

Re-decide in M82 after RAW CONVERSION semantics are settled (grey it for added sizes, or retain the crop) and CROP is covered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
