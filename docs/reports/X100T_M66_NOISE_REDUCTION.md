# X100T M66: noise reduction modes

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track B (evidence-gated). **Status: not implemented. Inventory stays BLOCKED. SMOOTH SKIN is not implemented.**

## 1. The target

FujiMod's NOISE REDUCTION page (read only, `reports/m66-prov/fujimod-manual-notes.md`):
- **Values:** +2..−2, plus four named modes: LUMA NR OFF, COLOR NR LOW, SPECKLE NR ONLY, NR OFF.
- **The steps:** the manual defines them by luma-NR multipliers per ISO band, for example +2 = 1.7× at ISO ≤1600 and 1.3× at 6400, and −2 = off up to ISO 640. Color NR is the same at every step.
- **The named modes:** each disables named stages: luma NR, the texture filter, demosaic smoothing, the color blotch filter, the color median filter.

**The brief's reported X100T references:**
- the NR field `ui_input_settings + 0x48c`;
- menu key 0x1f;
- Q setting 0x16e.

**The upstream reference:** a private upstream change (tho160 in the integration ledger, INV-20).
- It is not available locally, and its permission is unknown.
- Earlier reports found X70 structure offsets in the X100T code it compiles.
- Nothing from it was used.

## 2. What M66 established on the X100T

| Item | Address | Finding |
|---|---|---|
| NOISE REDUCTION setting | 0x16e | the same ID as the X70's Q setting; recipe key `high_iso_nr` (`x100t_fx_recipes.c`) |
| Imaging cache | 0x107df0c case 0x50 (0x107e2b8) | on a change of 0x16e, reads it through 0x8a092c and stores it at 0x152f424 |
| Stock values | −2..+2 | already applied by stock and recipes (M49 onward) |

## 3. Why nothing was built

- The named modes switch individual NR stages. Their registers or parameter tables on the X100T are not known.
- A multiplier on stock's step means the strength those stages are given, and that is unknown too.
- Writing a value outside −2..+2 into 0x16e or its cache would index past stock's NR tables.

- **No way to verify output.** The emulator does not model noise-reduction pixel processing: stock NR −2, 0 and +2 JPEGs are pixel-identical under emulation (M48, `X100T_TONE_AND_NR.md`). No new mode could be checked against flat, textured or edge scenes, so none was added (the brief forbids a nonfunctional NR menu).
- `ui_input_settings + 0x48c` and menu key 0x1f were not re-verified in M66. 0x16e is confirmed as the setting the cache reads.

**Next:** watch reads of 0x152f424 during a development; then find the NR parameter block and which stages it enables.

## 4. SMOOTH SKIN

- Not documented in any FujiMod manual page read.
- The brief forbids a generic global blur presented as SMOOTH SKIN, so none was built.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
