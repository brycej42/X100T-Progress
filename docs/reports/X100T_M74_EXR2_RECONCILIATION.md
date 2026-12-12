# X100T M74 — EXR II research reconciliation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track F. No Deep Research and no network. the private upstream repository and the approved fork were read only, and nothing was copied into the mod. The index grows from 25 to 29 assets (`X100T_EXR2_RESEARCH_INDEX.json` / `.md`; pre-change copies in `reports/m74-prov/pre-change/`).

## Sources used in M74

All were read only.

| Source | Used for | Applicability to the X100T |
|---|---|---|
| Experimental fork `crates/emulator-exr2-isp-face/src/face_detector.rs` | declared empty face results that complete FILM SIMULATION BKT | runtime verified on the X100T emulator. The 18.6 ms latency comes from **X-E2S** camera card 67 and is not measured on the X100T. |
| Experimental fork `crates/emulator-parts-sensor/src/sensor.rs`, `emulator-parts-lens` | focus latched at exposure, defocus blur | explains the M73 plan-c RAW difference (X100T_M74_RAW_INTEGRITY.md); emulator model only |
| Experimental fork `crates/emulator-camera/src/open.rs` (`power_on`) | which media survive a power cycle | target behavior of the harness (X100T_M74_TONE_PERSISTENCE.md) |
| Workspace `mod/x100t_still_effects.c`: Taylor Chapman's still-passes rule, "burst frames record without passes" | the burst matrix | the mod's own policy (X100T_M74_BURST_EFFECTS.md) |
| X100T_BRACKET_REPORT.md (this project, 2026-11-04) | bracket structure: per-mode slots, setters, face-detection completion | re-verified behaviorally on experimental build 4 (X100T_M74_FILM_BRACKETING.md) |

No other body's firmware was read. The X-E2S appears only through the emulator's declared constant.

## Compatibility matrix

`X100T_EXR2_COMPATIBILITY_MATRIX.md` gains one row: face-detector completion for bracketing.

* On the X100T it is required for FILM SIMULATION BKT.
* The emulator's model is shared across EXR II bodies.
* Its latency is measured on X-E2S only. The X100T's latency remains UNKNOWN.

No X70 routine was matched in M74.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
