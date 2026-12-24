# X100T M84 — Thumb-2 as the default

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Thumb-2 for the four SIZE_OPTIMIZED management files is the default emulator configuration. VERIFIED
in the emulator.** `X100T_THUMB=ARM` builds the all-ARM reference image (M83's default, 320,700 B). No other compiler
change was combined with this one (-Oz was measured separately and not adopted, MEMORY).

## 1. Evidence

* **Full regression on the intended default** (four Thumb files with playback on, guard 84; run concurrently with
  jobs before the switch): 3,687 passed, 0 failed, 1,449.84 s (`reports/m84-prov/thumb/regress-D.log`). The final
  regression repeats this alone on the switched default (FINAL_REGRESSION).
* **Interworking audit** (`interworking_audit.py`, copied from M83; `reports/m84-prov/interworking/`):
  * thumb-pb1: 225 Thumb and 163 ARM functions; 0 defects.
    * Calls and returns: 0 conditional or IT-block cross calls; 0 non-interworking pc writes.
    * Stack, registers and VFP: 0 misaligned stack, 0 register mismatches, 0 VFP issues.
    * Relocations and entries: 0 unexpected relocations; 13 ARM assembly entries OK; 21 assembly→Thumb crossings OK.
  * thumb-pb1-framing: 0 defects.
* **Image identity:** the default image is byte-identical to M83's qualified Thumb image (306,428 B, 0dd055e5). M83's
  kernel IT-state word rewrite is still installed whenever Thumb is linked (M83 THUMB2_QUALIFICATION section 4).

## 2. The A/B/C/D matrix

| Area | Result |
|---|---|
| Builds | all four link (PLAYBACK_DEFAULT section 4) |
| Playback | B = D on all 18 CROP sizes and both mixed cards |
| Effects and pixels | every-effect capture: the ARM (B) and Thumb (D) JPEGs are byte-identical (SHA-256 274777d0…, 7,255,783 B; m84-stk-every vs m84-stk-every-arm) |
| Persistence, recipes, card operations, RAW conversion | covered by the regression's native and host suites (3,687 tests) |
| Cold boot | covered by the regression's native and host suites (3,687 tests) |
| Stack | the still-pass task's high-water mark is the same in ARM and Thumb (TASK_STACK) |

## 3. Switch

`THUMB` is SIZE_OPTIMIZED when `X100T_THUMB` is unset. It is empty when the variable is `ARM` or empty. Otherwise it is
the listed files, and a file outside SIZE_OPTIMIZED is still refused. Windows can drop empty variables, so `ARM` is the
explicit spelling.

## 4. Scope

Only the four management files are Thumb. Upstream a private upstream change's general Thumb conversion (closed, unmerged) is not
qualified by this result and was not adopted.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
