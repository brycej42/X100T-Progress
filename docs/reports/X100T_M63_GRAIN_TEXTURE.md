# X100T M63: GRAIN TEXTURE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: NOT IMPLEMENTED.** The behavior is undocumented.

**M62 correction:** M62 called GRAIN TEXTURE redundant with our grain size. That classification is withdrawn: size changing pixels does not show that texture is the same control.

## 1. Documented controls (FujiMod manual, GRAIN EFFECT and CLARITY page, read 2026-12-05)

| Control | Options | Documented meaning |
|---|---|---|
| STRENGTH | OFF, WEAK, STRONG | how strong the grain is |
| SIZE | SMALL, LARGE | how coarse the grain is |
| TEXTURE | **not listed** | "the texture of the grain applied to the image". The page does not say how it differs from SIZE or STRENGTH |

## 2. Ours

- Taylor Chapman's grain engine (adapted M43, protected, unchanged) exposes:
  - **ROUGHNESS:** OFF / WEAK / STRONG (`m63-g-grain` s13, s14);
  - **SIZE:** `FX_GRAIN_SIZE`.
- These match the manual's STRENGTH and SIZE.
- No third grain parameter is documented, so no property (distribution, clustering, correlation, shape, luminance dependence) can be chosen as "texture" without inventing it.

## 3. Disposition

- No TEXTURE control was added.
- **Unblocks it:** a documented option list and definition, or a measurable reference implementation that may be used.
- **Then:** an independent extension outside Taylor's protected files, keeping OFF, the existing seeds, ACROS, all nine output sizes and RAW integrity.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
