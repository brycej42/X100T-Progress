# X100T M84 — Task stacks

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **The still pass's owning task, its exact stack bounds, and its high-water mark are VERIFIED in the
emulator (passive).** Remaining margin on the measured paths: **1,320 B of 3,072 B**.

## 1. Owner and bounds

All read passively, from the kernel's own records.

* The kernel's task creation records start at 0x40059af0, 0x28 B each:
  * entry at +8;
  * priority − 1 at +0xc;
  * stack size at +0x10;
  * stack base at +0x14;
  * id at +0x20.
* The task table is kernel0_task_table 0x4005DB38. The running task is at 0xFFF0042C (kernel 0).
* Jobs: m60/qual80/m84-stk-tasks, m84-stk-tasks2.

**The still pass runs on task 27:**

| Field | Value |
|---|---|
| Entry | 0x982104 |
| Priority | 9 |
| Stack | [0xD7DF00, 0xD7EB00), 3,072 B |

Sibling tasks with the same entry: id 29 (priority 6) and id 30 (priority 3). M82's pass entry SP, 0xD7E9C8, is
inside task 27's stack.

Stock fills every task stack with the task id byte at creation. FUN_009c71c0 checks the lowest 16 bytes (four words)
and raises −64 through FUN_009c4970 on mismatch. Bytes still holding the id byte have never been written since boot.
Reading the whole stack area once after a run (0xD65300–0xDB3B00, `--peek`) therefore gives each task's high-water
mark. That count includes interrupt frames, because the kernel saves context on the interrupted task's stack.

## 2. Measurements

`reports/m84_tools/stack_runs.py`, `reports/m84-prov/stack/high-water.json`. Approved runner, default build unless
noted.

| Run | Task 27 deepest use | Untouched above the base | Guard |
|---|---|---|---|
| stock after boot (experimental, stage A) | 236 B | 2,836 B | intact |
| stock one shot (experimental, stage A) | 496 B | 2,576 B | intact |
| stock one shot, approved runner (`--control`) | 496 B | 2,576 B | intact |
| mod, no effects, FINE L 3:2 | 676 B | 2,396 B | intact |
| mod, every effect (M83 drive), FINE L 3:2, the largest JPEG (7,255,783 B) | 1,752 B | 1,320 B | intact |
| every effect, ULTRAFINE (8,041,424 B) | 1,752 B | 1,320 B | intact |
| every effect, FINE+RAW | 1,752 B | 1,320 B | intact |
| every effect, three shots | 1,752 B | 1,320 B | intact |
| every effect, ARM reference build | 1,752 B | 1,320 B | intact |

Two runs failed and measured nothing beyond capture; both are preserved:

* **every effect + FILM SIMULATION BKT:** the drive entered bracketing after the effects and the runner stopped with
  "Warp source written 0 times". No shot was taken; the 236 B reading is boot level and is not a measurement.
* **every effect + RAW CONVERSION in playback:** the runner stopped with "JPEG marker prefix is invalid" during the
  conversion step. The reading equals capture; it is not claimed to include the conversion.

**Established margin:** 1,320 B (43%) on task 27 for capture, ULTRAFINE, FINE+RAW and repeated shots with every
effect, in both ARM and Thumb.

Not established:

* FILM SIMULATION BKT and RAW CONVERSION paths (the runs above).
* The IRQ-mode stack (its bounds were not read).

## 3. Other tasks

The ten lowest margins in any run are all stock tasks, and each is the same with and without the mod. Examples:

* task 110 (priority 1): 344 B free of 1,024 B in every run, including stock;
* task 44: 1,172 B of 3,072 B;
* task 1: 1,232 B of 3,072 B (1,700 B used in stock, at most 1,840 B with the mod);
* task 33: 1,540 B of 4,096 B (2,300 B in stock, 2,556 B with every effect).

The mod raises task 27's use from 496 B to 1,752 B. It changes tasks 1, 33 and 43 by at most 256 B. No guard broke.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
