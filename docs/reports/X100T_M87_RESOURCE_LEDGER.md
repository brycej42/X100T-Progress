# X100T M87 — Resource ledger

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. The experimental allocation is unchanged: **327,680 bytes at 0x5a0000**. M87 added no memory region, no spill area, and no lasting buffer.

## 1. Code, constants and fixed data

| Feature alone on M86's default | Bytes | with -Oz | Where | When it runs |
|---|---:|---:|---|---|
| Phone copies in the photo's shape | 256 | 384 | default | eight calls when a copy is made |
| Favorite overwrite warning | 1,088 | 1,120 | default | only while a question is shown |
| VIGNETTE in RAW CONVERSION | 160 | 160 | default | one pass per conversion |
| CUSTOM SETTINGS BKT | 3,669 | 3,701 | default | three copies of settings per press |
| Names for C1–C7 | 1,984 | 1,728 | default | while the lists are drawn |
| FILM ROLL | 6,372 | 6,372 | option | one settings write per exposure |
| FRAMING STYLE | 3,424 | 3,456 | option | two or four rectangles per screen refresh |

| Combined | Bytes | Free |
|---|---:|---:|
| M86 default | 307,576 | 20,104 |
| **M87 proposed default** | **311,529** | **16,151** |
| + FILM ROLL | 316,112 | 11,568 |
| + FRAMING STYLE | 313,193 | 14,487 |
| + both | 317,456 | 10,224 |

Measured by building each one (`reports/m87_tools/sizes.py`). Parts do not add up exactly, because features share code.

## 2. Fixed state (inside the mod's existing 64 KB state area)

| Block | Bytes | Owner | Lifetime |
|---|---:|---|---|
| Name being typed | 256 | CUSTOM SETTING NAMES | while powered |
| The new menu rows | 192 | menu | while powered |
| Slot labels | 128 | names, bracket, roll | while powered |
| Roll label | 16 | FILM ROLL | while powered |
| Shooting options | 64 | bracket, roll, framing | while powered; saved in the settings file |

All blocks are checked for overlap at build time. On the card, options and the roll use 40 of the 52 spare bytes in the 512-byte settings file; names use the
text file `SETTINGS.JSN`.

## 3. Working memory during a photo

| Item | Bytes |
|---|---:|
| Lent by stock for one photo | 2,466,592 |
| Largest stage, HALATION | **503,168** |
| CLARITY | 377,088 |
| SMOOTH SKIN | 95,264 |
| VIGNETTE tables | 11,528 |

Stages run one after another and hand their memory back, so the most ever in use is the largest stage. M87 changed no stage.
CUSTOM SETTINGS BKT adds none: each frame uses the lease its photo always had. RAW CONVERSION still has no lease; VIGNETTE works there because its small tables
fit in the image (X100T_M87_RAW_CONVERSION.md).

## 4. Stacks and time

| Resource | Largest use | Limit |
|---|---:|---:|
| Task 27 stack | 1,760 | 3,072 |
| Lowest free stack of any task (110, stock's) | 344 free | 1,024 |
| Interrupt stack, seen | 912 | 40,960 |
| Longest dispatcher wait during a pass | 0.078 s | stock's own longest is 2.58 s |

Details: X100T_M87_TASK_STACK.md, X100T_M87_SCHEDULING.md.

| # | Question | Class |
|---|---|---|
| 64 | Largest scratch allocation | VERIFIED (emulator; HALATION, 503,168 bytes, unchanged code) |
| 68 | Did a new feature run out of a resource? | VERIFIED (emulator; none did) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
