# X100T M84 — SMOOTH SKIN

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **No new photographic validation in M84. UNEXERCISED with real portraits.** No photograph was downloaded:
a download needs explicit approval, and none was requested. No face or skin awareness is claimed; the engine is
level-driven.

## 1. Carried evidence

* **M82:** native SMOOTH SKIN OFF, WEAK and STRONG are qualified in emulation. STRONG inside RAW CONVERSION leaves the
  plain conversion's pixels (status 6).
* **M83** (procedural fixtures, six skin tones per plane, `X100T_M83_SMOOTH_SKIN_PORTRAITS.md`): OFF is
  pixel-identical. WEAK and STRONG soften textured regions in a measured, ordered way, and they also change non-skin
  textured regions, so it is level-driven, not skin-aware.

## 2. M84

* The every-effect stack runs include SMOOTH SKIN STRONG. The ARM and Thumb outputs are byte-identical, and task 27's
  stack use is 1,752 B with it (TASK_STACK).
* Non-skin changes that remain:
  * textured non-skin regions such as hair, fabric and foliage are softened at WEAK and STRONG;
  * flat regions are unchanged.

## 3. Remaining condition

Legitimately licensed, attributed portrait photographs, with an explicit download approval, measured per level.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
