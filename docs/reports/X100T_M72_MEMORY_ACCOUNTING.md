# X100T M72 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority H. **Measured only.**

* The runtime-routine fold is not adopted, and no bytes are reported as reclaimed.
* No guest memory region, full-resolution buffer or spill is added.
* `memory_layout.py` keeps every check. Its one change is the recipes state block (below).

## Image (M71 tool `reports/m71_tools/memory.py` on the plan-d build, the final M72 image; `reports/m72-prov/memory/memory.json`; plan-b's measurement kept as `memory-plan-b.json`)

| | M71 (m68-final, e9a1f9b4…) | M72 plan-d (cc9adf19…) | Change |
|---|---|---|---|
| Image bytes (fx.bin) | 306,168 | 308,156 | +1,988 |
| .text (code and read-only data) | 107,164 | 109,052 | +1,888 |
| .data | 32 | 32 | 0 |
| .bss (written into fx.bin as zeros) | 198,936 | 199,036 | +100 |
| .ARM.exidx | 16 | 16 | 0 |
| Card budget | 327,680 | 327,680 | — |
| **Headroom** | 21,512 | **19,524** | −1,988 |

Plans in order: plan-a 307,932, plan-b 307,964, plan-c 307,996, plan-d 308,156 bytes.

Largest additions, from `llvm-nm --print-size` of the M71 and plan-b ELFs (plan-d's `x100t_fx_tone_after` measured
separately):

| Symbol | Bytes |
|---|---|
| `x100t_fx_tone_after` (mix on stock's lookup, three key ranges) | 904 (plan-b: 724) |
| `put_tone` (recipe writer) | 316 |
| `recipe_layer` (+ inlined `tone_input`) | +240 |
| `x100t_fx_tone_chosen` / `_key` / `_mix` | 76 / 60 / 64 |
| `x100t_fx_tone` report + `x100t_fx_tone_suspended` | 32 + 4 |
| `x100t_fx_start` / `x100t_fx_conversion_developing` (suspension) | +16 / +12 |
| effect tables (`fx_limits`, `effect_item`, `before_*`) | +2 each |

The plan rows for the 14 new menu records are placed by the installer plan (`fx_menu.tone_choices`), not in the image.

## State block (outside the image)

* `x100t_fx_recipes` (7 recipes) grew from 7 × 50 to 7 × 52 = 364 bytes (0x16c).
* Its block in `memory_layout.STATE_BLOCKS` grew from 0x160 to 0x170 at base 0x2400. It now ends at 0x2570, inside
  the free span 0x2560–0x2600.
* The layout's overlap and bounds checks are unchanged and pass.

## The 152-byte fold (H): measured, not adopted

* M71 counted 152 bytes of identical runtime-routine bodies:
  * `__aeabi_memclr`, `__aeabi_memclr4` and `__aeabi_memclr8` (28 B each);
  * `__aeabi_memcpy`, `__aeabi_memcpy4`, `__aeabi_memcpy8` and `memcpy` (32 B each).
  * Folding keeps one of each, which removes 2 × 28 + 3 × 32 = 152 bytes.
* M72 linked both ways from the same source. `X100T_FOLD_RUNTIME` makes the duplicates aliases; it is off by default,
  and the default build is byte-identical without it. Output: `reports/m72-prov/memory/fold.json`.

| Build (plan-a source) | Image bytes | sha256 |
|---|---|---|
| default | 307,932 | d5522f2e… |
| folded | 307,804 | e6fe4d93… |
| **linked saving** | **128** | — |

* The linked saving is 128 bytes, not 152. Section alignment after the removed bodies absorbs 24 bytes.
* The folded build was **not** run through the regression, the emulator runs or the installer plan. By the brief, its
  bytes are therefore not reported as reclaimed.
* It is not adopted. It would change symbols that every effect uses for 128 bytes, while 19,524 bytes of headroom
  remain.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
