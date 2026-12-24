# X100T M79 — SMOOTH SKIN (Track F)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. **Classification: deferred (not integrated).** Nothing about SMOOTH SKIN changed in M79.

## Facts carried from M78 (X100T_M78_SMOOTH_SKIN.md)

* Code at -Os: about 4,748 B (3,452 + 1,296).
* Per-shot scratch at 4896 width: 95,240 B.
* Gain tables live in code.

## Why it was not integrated in M79

**Code fits.** The M79 headroom is 15,852 B, which leaves about 11,100 B after SMOOTH SKIN.

**Scratch is the blocker.** Integration needs 95,240 B of per-shot scratch from the record-object lease. M79 does not know whether the lease can supply that next to the other effects:

* the lease's free size during a shot with every effect on has not been measured. VIGNETTE alone takes 11,528 B of it;
* the brief forbids unverified memory allocations and additional full-resolution buffers.

Integration also needs:

* a menu row and the native walkthrough of each of its options;
* recipe key handling;
* photographic validation with skin tones.

That is a milestone of its own. It is ranked in `X100T_NEXT_MILESTONE.md`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
