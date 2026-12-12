# X100T M70 — SMOOTH SKIN: evaluation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C. Read only. **Deferred: not implemented.**

## Findings

| Question | Answer | Source |
|---|---|---|
| Documented definition | none: the FujiMod manual pages read do not describe SMOOTH SKIN | `reports/m66-prov/fujimod-manual-notes.md` |
| Upstream implementation | Christopher Rudmin's X-E2S refit (a private upstream change's description, saved M40): a `smooth-skin` mod, OFF / WEAK / STRONG, quarter-resolution on both cores, about 1.27 s per still; it replaces color-film grain while on | a private upstream change's description (not published) |
| Source available and authorized here | no: the private upstream repository at `<private rev>` has no `smooth-skin` mod; the PR source is not local and its permission is not established | `mods` (private source) listing |
| Stock X100T equivalent | none: X100T 1.11 has no SMOOTH SKIN control; the X-A bodies' "portrait enhancer" scene mode is not an X100T feature | `fork/fujimod/catalog/bodies/xa*/controls.json` |
| Can the emulator evaluate it | partly: a mod-side CPU pass would render, but m70-skin's skin and non-skin regions carry the same texture, so a skin-selective effect would be measurable | X100T_M70_PHOTOGRAPHIC_TEST_SUITE.md |

## Decision

The brief requires an established definition and an authorized path, and forbids generic full-image blur. Neither condition is met, so nothing was built and no option names were invented. The m70-skin scene is ready for when a definition and a permitted source exist.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
