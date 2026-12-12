# X100T M73 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track F. Measured from the builds' own ELF and image (`reports/m71_tools/memory.py`, unchanged). **Status: one change (+128 bytes); no optimization adopted; nothing reported as reclaimed.**

## Image

| Build | Image bytes | sha256 | `.text` | `.bss` in image | Headroom to 327,680 |
|---|---|---|---|---|---|
| plan-d (M72 final, build 30120) | 308,156 | `cc9adf19…666c` | 109,052 | 199,036 | 19,524 |
| plan-e (failed attempt, build 19968) | 308,284 | `efb9d8da…` | — | — | 19,396 |
| **plan-f (M73 final, build 11640)** | **308,284** | `d47511d1…58bb` | 109,180 | 199,036 | **19,396** |

* plan-f adds `x100t_fx_action_value` (120 bytes, at 0x5a8010) and changes one branch in `x100t_translate_entry`. `.text` grows by 128 bytes (120 plus alignment). `.data`, `.bss` and every state block are unchanged.
* plan-f's tone report moves from 0x5deb78 to 0x5debf8 (the code before it grew). The state blocks (`x100t_fx_select` 0x5f1800, `x100t_fx_values` 0x5f2c00) do not move.
* `memory_layout.py`'s overlap and bounds checks pass unchanged (focused tests and the final regression).
* Output: `reports/m73-prov/memory/memory-plan-f.json`, `.txt`.

## Candidates

| Candidate | Measured | Decision |
|---|---|---|
| Identical runtime routines (`memcpy` / `__aeabi_memcpy*`, `__aeabi_memclr*`) | 152 bytes by body (still 152 in plan-f); 128 bytes linked (M72, `reports/m72-prov/memory/fold.json`) | not adopted: the folded build has not been through the regression, the emulator runs and the installer plan, and 19,396 bytes of headroom remain |
| The rest of `.bss` written as zeros into the image (199,036 bytes) | measured: the largest share of the image | not changed: the loader's image format and checks would change |

Nothing was reclaimed. Photographic precision, spill (disabled) and allocations are unchanged; no new full-resolution buffer was added.

## Runtime

No new state block, persistent field or identifier was added. The recipe cursor reads M67's active file name, which already existed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
