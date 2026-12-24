# X100T M83 — Stack margin (Track E)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17.

**Classification: VERIFIED in emulation as an upper bound for the measured run; HOST-ONLY for every other path.**

- Read-only: no stack canary, fill pattern or guard word was written anywhere.
- The stack's lower limit (the owning task's allocation) is still not established, so no margin to a limit is claimed.

## 1. Static bounds (`reports/m83_tools/stack_static.py`, M82's analysis on the frozen M83 source)

| Build | Image | Bounds | Against M82 | Still pass |
|---|---|---|---|---|
| ARM default (`m83-prov/stack/static-arm.json`) | 320,700 B | 28 | identical, all 28 | 1,568 B |
| Thumb (`m83-prov/stack/static-thumb.json`) | 306,428 B | 28 | identical, all 28 | 1,568 B |

- DATE STAMP's text rendering (1,280 B frame) still sets the bound.
- M83's B-26 change (`tone_list`, the narrowed save checks) did not deepen recipe parse or save: both keep M82's frames.

## 2. Dynamic watch (read-only bus watch on the shooting task's stack)

All four runs use the same scene:

- The M82 every-effect run (m82-st-every-l32) with DATE STAMP on, through native keys, one shot.
- The pass enters at SP 0xD7E9C8 (M82, `X100T_M82_STACK_MEASUREMENTS.md`).
- A watch records every CPU access in a window below that SP, with its PC. It starts at the drive's last token, after
  the menus, and stops after the shot (`WATCH_STOP`).
- A mod PC is one in 0x5A0000–0x5F0000.

| Run | Image | Window | Records | Mod-PC accesses | Lowest mod access | Other |
|---|---|---|---|---|---|---|
| m83-probe-stk4k-arm | 320,700 | 0xD7D9C8–0xD7E9C8 (4 KB) | 2,000,000 (bound reached) | 185 PCs | 0xD7E8F0 (write, pc 0x5B76C4) | stock reads from 0xD7DF00 (pc 0x9C721C) |
| m83-probe-stk4k-thumb | 306,428 | same | 2,000,000 (bound reached) | 185 PCs | 0xD7E8F0 (write, pc 0x5B3E74) | same stock reads |
| m83-probe-stkb-arm | 320,700 | 0xD7D9C8–0xD7E3A8 (below the 1,568 B bound) | 24, bound not reached | **0** | — | 24 stock reads, pc 0x9C721C–0x9C7250 |
| m83-probe-stkb-thumb | 306,428 | same | 24, bound not reached | **0** | — | the same 24 stock reads |

**4 KB windows.** Both reached the 2,000,000-record bound. The stkb runs show that the deeper part of this window
(0xD7D9C8–0xD7E3A8) sees only 24 accesses, so nearly all records fall within 1,568 B of the entry SP. The runs do not
record where in the shot the bound was reached. Their lowest mod access, 0xD7E8F0 (216 B below the entry SP), is
therefore only the deepest seen before the bound. They are kept as recorded. An earlier 64 KB window also reached the
bound (`m83/attempts/stk-wide-window`).

**Below-bound windows.** These record from the end of the drive through the shot without reaching the bound:

- No mod instruction, ARM or Thumb, read or wrote deeper than 1,568 B below the pass's entry SP.
- The static bound is not exceeded in this run.
- This is an upper-bound confirmation for one drive. It is not a measurement of the pass's actual depth.

**Thumb runs.** Their kernel peeks read `msr spsr_cxsf` (01f06fe1/00f06fe1) at all four sites, so they ran with
a private upstream change correction installed.

## 3. Not established

- The owning task's stack allocation (its lowest legal address) is unknown, so the margin below 0xD7D9C8 is unmeasured.
- Paths other than this drive (RAW CONVERSION, playback RESIZE, recipe save) rely on the static bounds only.
- Interrupt nesting on top of the deepest frame was not modeled.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
