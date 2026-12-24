# X100T M86 — Resource ledger

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. The experimental allocation is unchanged: **327,680 bytes at 0x5a0000**. M86 added no memory region, no spill area and no
lasting storage.

## 1. Code image

| Item | Bytes |
|---|---:|
| M85 default | 306,428 |
| + BLACK framing | 560 |
| + playback film icons | 236 |
| + photo record | 352 |
| **M86 proposed default** | **307,576** |
| Free | **20,104** |
| -Oz option would free | 2,756 more |
| CUSTOM SETTINGS BKT (development only) would use | 1,164 |

Sizes are read from recorded plans. The parts add up exactly.

## 2. Working memory during a photo

| Item | Bytes | Source |
|---|---:|---|
| Lease stock grants for one shot | 2,466,592 | M80, unchanged pass code |
| Largest single stage (HALATION) | 503,168 | M81, measured |
| CLARITY | 377,088 | M81 |
| SMOOTH SKIN | 95,264 | M81 |
| Left over at the worst case | 1,963,424 | M81 |
| RAW CONVERSION | no lease | HALATION, CLARITY and VIGNETTE are skipped there |

Stages run one after another and return their memory, so the largest use is the largest stage, **503,168 bytes**, not a sum. M86 changed no
effect stage, so these figures stand.

## 3. Stacks

| Stack | Size | Most used | Left |
|---|---:|---:|---:|
| Task 27 (JPEG and effects) | 3,072 | 1,744 (M85: 1,752) | 1,328 |
| Task 110 (boot initialization, stock code only) | 1,024 | 680 | **344, the lowest** |
| Interrupt stack | — | 912 | 3,184 zero bytes seen below it |

Details: X100T_M86_TASK_STACK.md.

## 4. What each candidate feature would need

| Feature | Code | Memory | Verdict |
|---|---|---|---|
| CUSTOM SETTINGS BKT | 1,164 bytes, measured | none | fits |
| Custom setting names | not measured | 160-byte card file | needs text entry (B-04) |
| Film Roll | not built natively | fits existing settings buffers | needs a native screen |
| Upstream grain store (a private upstream change) | — | 101,696 bytes | does not fit |
| LINE or SEMI-TRANSPARENT framing | unknown | unknown | needs overlay drawing (B-15) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
