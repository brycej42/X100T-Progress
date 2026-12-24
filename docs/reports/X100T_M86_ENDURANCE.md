# X100T M86 — Endurance

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Approved emulator, M86's proposed default, every effect on.

## 1. Runs

| | Short run | Nine from brackets | **Long run** |
|---|---:|---:|---:|
| Photos | 3 | 9 | **12** |
| Failures | 0 | 0 | **0** |
| Passes begun / ended | 3 / 3 | 9 / 9 | **12 / 12** |
| Working memory taken / returned | 3 / 3 | 9 / 9 | **12 / 12** |
| Times it was refused | 0 | 0 | **0** |
| Task 27, most used | 1,744 | 1,744 | **1,744** |
| Lowest margin of any task | 344 | 344 | **344** (task 110) |

The long run changed film twice. Its files carry PROVIA, then Velvia, then ASTIA, four each. One pass took 5.27 to 5.50 s of emulated time, and
the last was no slower than the first.

A first attempt stopped after four photos because the test's own menu route could not reach the film picker. It is kept in
`m59-experimental/m86/attempts/endure-film-row`.

Between photos the runs open and leave the menu, playback, the Q menu, and the film picker, in turn.

## 2. What "clean" means here

* Every pass that began also ended, and every memory lease taken was given back. Both counts must be above zero.
* All task stacks keep their guard bytes.
* Stacks do not keep growing. From the short run to the long one, three of stock's own tasks went slightly deeper: task 9 by 8 bytes, task 80 by 36
  and task 44 by 48. The long run also uses the Q menu and film changes, which the short one does not. Task 44 still has 1,124 bytes left.
  Every other task is identical. Whether those three would grow further over hundreds of photos was not measured.

## 3. Limits

These are minutes of emulated shooting, not days. Battery, heat and a real card are not modeled.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
