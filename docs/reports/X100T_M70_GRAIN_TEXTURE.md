# X100T M70 — GRAIN TEXTURE: evaluation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C. Read only. **Deferred: not implemented** (inventory status BLOCKED, unchanged).

## Findings

| Question | Answer | Source |
|---|---|---|
| Documented definition | the GRAIN EFFECT page names TEXTURE but lists no values (STRENGTH OFF/WEAK/STRONG and SIZE SMALL/LARGE are listed) | `reports/m66-prov/fujimod-manual-notes.md` |
| Upstream | `grain-texture` appears only as a name among the private upstream still passes (a private upstream change's description); no definition | a private upstream change's description (not published) |
| Taylor Chapman's grain engine | exposes strength and size only; not modified, not extended | inventory entry GRAIN TEXTURE (M66) |
| Current X100T grain | GRAIN EFFECT (STRENGTH, SIZE) unchanged, emulator partial | inventory |

## Decision

Without a defined TEXTURE parameter, any value set would be invented, and Taylor's protected engine may not be changed to add one. Nothing was built.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
