# X100T M62: WB SHIFT for added films

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: NOT REACHED.**

**What exists:**
- **Stock WB SHIFT** is a row of stock RAW CONVERSION. It was seen in experimental build 4 (`X100T_M62_RAW_CONVERSION.md` §1, h s15/s19).
- **Shooting WB SHIFT** for our added films is the stock shooting control. Our films do not replace it (M52 behavior, unchanged).

**Dependencies:**
1. Added films in RAW CONVERSION (`X100T_M62_RAW_CONVERSION.md` §3), which needs the experimental mod loader.
2. Upstream `fb4c915358` (a private upstream change): permission unknown, absent locally. Not used.

**Verification carried forward:**
- each added film with R/B shifts at the extremes and at 0;
- the stored JPEG's `0x100a` WB fine-tune maker-note value;
- a pixel comparison against an unshifted conversion.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
