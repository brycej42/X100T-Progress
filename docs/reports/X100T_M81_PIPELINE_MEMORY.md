# X100T M81 — memory measured inside the still pass (Track E)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Approved emulator and runner, native keys, chart scene. Development build: `X100T_FX_DEFINES=X100T_PIPELINE_MEMORY` with `X100T_SMOOTH_SKIN_LEVEL=2` (plan `reports/m81-prov/plan-pipe`, code 321,188 B). No camera.

**Classification: VERIFIED in the emulator** for the lease, measured during the pass. Stack depth inside the engines is not measured (DEFERRED).

## 1. Instrumentation (compiled only on request)

* `fx_memory_take` records the lease's high-water mark (`x100t_fx_memory_peak`).
* The pass samples it, and the stack pointer, at every stage boundary into `x100t_fx_pipeline[18]`: passes, lease bytes, the pass's high-water mark, the largest over passes, the stack pointer at entry, the lowest sampled, and the mark after each of clarity, Chrome, VIGNETTE, SMOOTH SKIN, grain, halation, light leaks, mono color, borders, negative, stamp and the end.
* Without the define nothing is built; the default object is unchanged (`reports/m81_tools/skin_build_check.py`).

## 2. Results (`m81-pipe2-*`)

Every effect on: grain STRONG LARGE, halation STRONG WARM MEDIUM, Color Chrome and FX Blue STRONG, clarity +3, VIGNETTE STRONG, SMOOTH SKIN STRONG.

| Run | Lease | High-water mark | After clarity → … → halation → end | Pass (M instr.) |
|---|---|---|---|---|
| every, L 3:2 FINE | 2,466,592 | **503,168** | 377,088 (clarity) … 503,168 (halation) | 1,716 |
| every, L 65:24 | 2,466,592 | 503,168 | same | 1,501 |
| every, FINE+RAW | 2,466,592 | 503,168 | same; one pass recorded | 1,716 |
| every, ULTRAFINE | 2,466,592 | 503,168 | same | 1,716 |
| effects off (SMOOTH SKIN STRONG only) | 2,466,592 | **95,264** | 0 until SMOOTH SKIN, then 95,264 | 664 |

* Stages rewind the lease, so the mark is the largest single stage, not a sum. Halation's workspace is the largest (503,168 B), then clarity (377,088 B); SMOOTH SKIN's 95,264 B (the 95,240 B scratch, 32-byte aligned) fits under both.
* The lease keeps **1,963,424 B** unused at the worst case measured. M80's arithmetic ceiling was 514,696 B; the measurement is 11,528 B lower.
* The halation size depends on the HALATION SIZE setting; only MEDIUM was measured.
* **Stack:** the boundary samples equal the entry value (14,150,088 = 0xD7E9C8) in every run, so the stage calls return to one depth. The engines' internal depth needs `-fstack-usage` or stack painting; not done.
* **BSS** (unchanged, static): grain 104,460 B, Color Chrome 50,372 B, recipe store 35,100 B; halo tables 36,168 B in `.state_bss`.
* **RAW CONVERSION** has no lease. Lease stages skip there (VIGNETTE status 2 in `m81-gconv-vig-l32`), so the conversion pass's lease use is 0.

No allocation was added; no new full-resolution buffer; nothing placed in 0x004D0000–0x00600000 other than the instrumented build's code.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
