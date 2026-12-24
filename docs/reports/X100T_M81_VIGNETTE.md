# X100T M81 — remaining VIGNETTE workflows (Track H)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Experimental build 4, stage G, plan `reports/m81-prov/plan-m81`, under the M80 supervisor; VIGNETTE STRONG set by an FXSETS record (`m81-vig-strong-FXSETS.BIN`, value 22 = 3). No camera.

**Classification: PARTIAL.** Two workflows are now exercised; the rest stay UNEXERCISED.

| Workflow | Run | Result | Status |
|---|---|---|---|
| FILM SIMULATION BKT with VIGNETTE | `m81-g-fbkt-vig` (M74's bracket keys, empty face results) | three frames DSCF0001–0003, each 4896×3264; report `x100t_fx_vignette` = status 0, grade 3, window 4896×3264, **3 passes** (one per frame) | VERIFIED (emulator) |
| RAW CONVERSION with VIGNETTE | `m81-gconv-vig-l32` | conversion completes (DSCF0002 4896×3264); report status **2**, grade 3: no lease in RAW CONVERSION, so VIGNETTE is skipped there, as HALATION and CLARITY are (M68) | VERIFIED as designed: VIGNETTE is not applied in conversion |
| Recipe duplicate, update, rename, compare with a VIGNETTE recipe | — | not run | UNEXERCISED |
| Natural-scene set | — | chart and sensor scene only | UNEXERCISED |
| SMOOTH SKIN with VIGNETTE (order) | `m81-pipe2-every-*` | both applied in one pass, VIGNETTE before SMOOTH SKIN | VERIFIED (development build) |

The bracket frames' pixel falloff was not measured separately; the report words show the pass ran on each.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
