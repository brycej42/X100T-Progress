# X100T M80 — SMOOTH SKIN (Track I)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. **Classification: DEFERRED.** SMOOTH SKIN is not implemented and not photographically verified.

## Memory

The brief allows Track I only after memory is established. M80 established part of it (X100T_M80_RUNTIME_MEMORY.md).

**In a shot:**

* The lease is 2,466,592 B (emulator-observed).
* The current effects take at most 514,696 B of it.
* M79's estimate for SMOOTH SKIN (from upstream a private upstream change, rev `d41ebb72`) is 95,240 B per shot at 4896 width.
* So it would fit with about 1.86 MB to spare.

**In RAW CONVERSION** there is no lease, so SMOOTH SKIN would be skipped there, as HALATION and CLARITY are (M68).

**Code:** about 4,700 B. That fits the 14,476 B headroom and leaves about 9,700 B.

## Why not in M80

The integration still needs:

* the menu row and its native walkthrough;
* recipe keys;
* skin-tone photographic validation at all five levels (§14);
* a lease measurement *during* the pass with every effect on, rather than the arithmetic above.

Track A's playback work and the build 9 runner took M80's time. Ranked for M81, after B-21.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
