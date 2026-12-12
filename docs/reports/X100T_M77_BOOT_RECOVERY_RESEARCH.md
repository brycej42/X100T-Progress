# X100T M77: boot and recovery research (§37)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

**Research only.** M77 produced no installation package, no SD boot image and no recovery image.

| Upstream | State at cutoff | Relevance |
|---|---|---|
| a private upstream change (X100T SD boot v2 triggers and release pass) | open | Describes SD-boot triggers for the X100T. We read it and copied nothing; the PR is unmerged and its license or permission for our use is unrecorded. |
| a private upstream change (EXR II held-button SD recovery for stage-1 NAND) | closed without merge | Recovery for a damaged stage 1. Not applicable without a safe-region verification. |

**Why this stays research.**

- No safe region has been verified for this camera.
- Physical testing is not ready.
- Any SD-boot or recovery path writes or depends on a boot stage. Exercising one needs a camera session that the standing restrictions forbid.

Inventory entry 52 (BOOT SETUP / boot resilience) stays BLOCKED, and entry 64 stays NOT IMPLEMENTED.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
