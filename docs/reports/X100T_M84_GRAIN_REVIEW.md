# X100T M84 — Grain review

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **No grain change was adopted.** GRAIN EFFECT OFF is unchanged (byte-identical pixel path; the regression's
grain suites pass). There is no AUTO grain mode in the X100T build; it stays absent and so disabled by default.

| Upstream | Proposal | Disposition |
|---|---|---|
| a private upstream change (open) | SMALL and LARGE grain from the X100VI law, with a store-leased template | REFERENCE ONLY. The X100T's grain levels are already qualified against its own metrics. a private upstream change's template needs memory outside the 327,680-byte allocation, which is not allowed. |
| a private upstream change (open) | GRAIN EFFECT AUTO: strength by ISO, one table for every body | DEFERRED. A per-ISO table for the X100T needs its own ISO-to-noise measurement. Its emulator sensor scene is fixed-noise, so a table cannot be verified in emulation. |
| a private upstream change (merged) | L1D cache timing walkthroughs for GRAIN | REFERENCE ONLY. Needs openfugaku-tools a private upstream change, which is not in build 10 (ranked for build 11, UPSTREAM_REVIEW). |

Remaining condition for any grain change: grain metrics per output (FINE, ULTRAFINE and RAW CONVERSION) that agree
with an X100T reference, plus unchanged OFF pixels.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
