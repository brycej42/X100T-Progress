# X100T M43 handoff: native grain and multi-resolution still processing (2026-11-28)

## Results

1. **Baseline:**
   - `m42-end` 655/655;
   - 2,238 passed, 0 failed, 0 skipped, 0 input mutations;
   - 78 handled code-buffer commits; the fix acted 0 times;
   - firmware, both FujiMod trees and Jake's checkout (HEAD `<private rev>`, 20 modified, 0 untracked) unchanged.

   Jake's tracking ref `origin/main` read `<private rev>` at the M43 baseline, as M42 recorded. **During M43 it moved again, to `<private rev>`.** The ref file was rewritten at 18:42:25 on 2026-11-28, outside this work: only read-only git was used here, with no optional locks. It is a tracking ref; HEAD, the working tree and the submodules are unchanged.
2. **Shutdown variants:** `visible` and `full` both complete normal power-off with the correction. They were rerun on the final correction as `m43-crash-fixed3-*`.
3. **Correction defect found and fixed:**
   - M42's gate accepted only faulting code in `_native.pyd`.
   - The S 3:2 runs died because the crossing write came from `ucrtbase.dll`'s memory copy.
   - The gate now identifies Unicorn's code-buffer allocation (as Unicorn's own handler does).
   - Run records now carry the full runtime identity: emulator hash plus correction source hash.
4. **All nine IMAGE SIZE combinations exercised:**
   - selected by native keys and confirmed by `ui_input_settings` `+0x54` (size) and `+0x64` (aspect) and by the JPEG;
   - **the still pass always sees the full 4896 × 3264 plane at `0x46a0e7c0`;** crop and resize happen after it, at encode (`X100T_M43_IMAGE_SIZES.md`, `reports/m43-prov/image_planes.json`).
5. **Native grain, emulator-native:**
   - The GRAIN menu (ROUGHNESS OFF/WEAK/STRONG, SIZE SMALL/LARGE; default OFF) drives Taylor's grain on the still plane, used with Bryce's permission.
   - It changes the emulated camera's JPEG: luma noise SD 1.03 for WEAK and 3.26 for STRONG; LARGE is coarser; it is luma only.
   - OFF and the fixed seed repeat exactly.
   - The settings persist over power-off and recall with C1 (`X100T_M43_NATIVE_GRAIN.md`).
6. **Stock-film controls:** PROVIA, Velvia and ASTIA confirmed at the shot and compared. Card film 200 decodes identical to ETERNA, its base.
7. **Regression at close:** 2,266 passed, 0 failed, 0 skipped, exit 0, 494.00 s, run alone on the verified fork with the correction (source `1df1d8e8…`) active (`reports/m43-prov/final/`); 0 input mutations of 2,805. Native exceptions, reported separately: 78 handled code-buffer commits, 0 corrections acting, 0 unexpected or fatal. Integrity verified.

## Corrections

85. M42 described the correction as acting only for faults by code in the native module, and its tests accepted that. M43 showed the crossing write can come from the C runtime. The gate is now the allocation.
86. M41 and M42 described the plane as "measured at L 3:2 only", which implied it might change with size. It does not: every size and aspect uses the same 4896 × 3264 plane.

## Run incidents

- **Crashed:** `m43-size-S-3x2` and `-rerun` (the correction defect). `-rerun2` is the diagnostic run with fault sites.
- **Plan error:** the `m43-film-card200*` runs used a value that is not in the picker (exit 1); corrected as `card24`.
- **Killed by a session restart:** `m43-crash-fixed2-*` (moved to `reports/m43-prov/killed/`).

## Open

- Pitch is not logged per run; it is validated per shot.
- Hidden-film, bracket and slot-icon behavior with grain armed: covered by the regression only.
- The compatibility rule's inputs are deferred (no new route).
- `uncached_alias` inferred; F14 UNKNOWN; movie and Wi-Fi NOT-EXERCISED; the candidate region unverified.

## Next (M44)

Halation and Color Chrome on the same verified route, with the same per-size validation and persistence checks. Then a test scene with mid-tones, for grain and tone evaluation.

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
