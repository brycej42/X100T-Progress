# X100T M87 — Stack space of the camera tasks

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. Approved emulator, every task stack read after each run by M86's strict readers, which refuse a number when a stack was not fully read.

## 1. The lowest margins

| Task | Free | Note |
|---|---:|---|
| 110 | 344 | stock's boot task |
| 98 | 500 | electronic finder in use; same on stock. 740 without the finder |
| 108 | 932 | same on stock |
| 1 | 1,064 | after recalling a slot and a recipe from a cold start |
| 87 | 1,100 | after a phone transfer |
| 55 | 1,144 | after a photo with every effect; same on stock |
| 44 | 1,172 | after three bracket frames; same on stock in the finder run |

Task 110 has the lowest margin of all, **344 bytes**. It is stock's boot task, it uses the same 680 of 1,024 bytes on stock without the mod, and its work ends before
the first photo. The mod adds nothing to it.

## 2. Task 27, which runs the mod's passes

| Run | Used of 3,072 |
|---|---:|
| Stock, one photo | 496 |
| CUSTOM SETTINGS BKT, three frames without effects | 684 |
| Every effect, one photo | **1,760** |
| Every effect, -Os build | 1,744 |

1,312 bytes stay free in the heaviest case. -Oz costs 16 bytes.

On experimental build 12 the same readers gave: LINE with the FILM ROLL counter on both displays, on a dark and a bright scene, and the same steps on stock
firmware: equal lowest margins. After a phone transfer: 344. After a movie was started and stopped (it ends in WRITE ERROR, B-10): 344.

## 3. Interrupt stack

M85 measured it at boot and in simple use. M87 read it on the proposed default image after boot, a RAW CONVERSION and a photo: **912 of 40,960 bytes** both times
(experimental build 12, run `m87-irq-G`).

Interrupts arrive when the emulator chooses, so this is the largest use **seen**, not a proven worst case. A camera may nest them differently.

| # | Question | Class |
|---|---|---|
| 65 | Lowest stack margin? | VERIFIED (344 bytes, task 110; stock's own, emulator) |
| 66 | Interrupt stack measured further? | DEVELOPMENT-ONLY (912 of 40,960 bytes after a conversion and a photo) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
