# X100T M86 — Task and interrupt stacks

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Approved emulator unless noted, M86's proposed default (307,576 bytes), every effect on. Read with M86's strict readers
(X100T_M86_MEMORY_INSTRUMENTATION.md), which refuse a number when a stack was not fully read.

## 1. Task 27, which runs the mod's passes

| Run | Photos | Passes begun / ended | Memory taken / returned | Most used, bytes | Left |
|---|---:|---:|---:|---:|---:|
| One photo, stock | 1 | — | — | 496 | 2,576 |
| One photo | 1 | 1 / 1 | 1 / 1 | 1,744 | 1,328 |
| One photo, FINE+RAW | 1 | 1 / 1 | 1 / 1 | 1,744 | 1,328 |
| Film bracket, one press | 3 | 3 / 3 | 3 / 3 | 1,744 | 1,328 |
| Three photos, menus between | 3 | 3 / 3 | 3 / 3 | 1,744 | 1,328 |
| Nine photos from brackets | 9 | 9 / 9 | 9 / 9 | 1,744 | 1,328 |
| Twelve photos, menus and film changes between | 12 | 12 / 12 | 12 / 12 | 1,744 | 1,328 |

Task 27 has 3,072 bytes. Stock alone uses 496. In RAW CONVERSION it uses 792 (experimental runner).

## 2. Task 110, the smallest margin

| | |
|---|---|
| What it is | The boot initialization task. Its work is finished before the first photo. |
| Stack | 1,024 bytes |
| Used | 680 bytes on stock **and** with the mod |
| Left | **344 bytes** |

The mod adds nothing to it. It has the lowest margin of any task, which is why M85 flagged it.

## 3. Task 29

Used 452 bytes, the same with and without the mod.

## 4. Interrupt stack

Highest use 912 bytes, measured in the experimental emulator. Interrupts there arrive at the times the emulator chooses, so this is the largest use **seen**, not a
proven worst case. A camera may nest interrupts the emulator does not produce. The figure stays PARTIAL.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
