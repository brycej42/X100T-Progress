# X100T M73 — multi-frame capture with the mod

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track E, bounded. Experimental build 4. **Status: a genuine CL burst completes with the mod, and every frame carries the half step.**

## Starting point (M72)

Stock CL completes in experimental build 4: 70 JPEGs from one held press (`m72-m-cl`). The first divergence from a single shot is CL's extra live-view reprogramming before each frame. The approved emulator's missing CL file (M59) is still unexplained (X100T_M72_MULTIFRAME_CAPTURE.md).

## M73 run

`m73-m-cl-hl+1.5` (group `multi`): stage G, **plan-f**, HL +1.5 set in SHOOTING MENU 2, DRIVE → CONTINUOUS (CL), one full press held for 200 M instructions, then `UNTILJPG`. Scene `m70-tone`, 1/500 s, f/8, ISO 200. This is one held press, not repeated single presses.

| Transition | Observed |
|---|---|
| Capture request | the held full press |
| First and later acquisitions | 15 frames |
| Processing and JPEG encoding | 15 distinct JPEG files (each SHA-256 differs) |
| Media write | all 15 on the card (`SAVE`) |
| Return to shooting | the run ended normally, rc 0 |

* Every frame decodes **pixel-identical** to the single plan-f HL +1.5 shot `m73-f-plan-f-hl+1.5` (maximum difference 0). So the mod's half-step mixing ran on every frame's still pass, not only the first.
* As in M72, the scene is static and the sensor model is deterministic, so identical pixels are expected; the files differ in metadata.
* No transition was missing in this run. The bounded question for the mod is answered: its still-path hook is per frame.

## Limits

* Frame rate, buffer depth, motion and AF are not exercised.
* The approved emulator was not run (M59's CL gap there is unchanged).
* Bracketing was not run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
