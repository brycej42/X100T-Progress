# X100T M84 — Task scheduling

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **No priority or scheduling change was made. Passive only.**

## 1. X100T facts

* The still pass runs on task 27 at priority 9 (TASK_STACK).
* Other tasks named in this report, from the same records:
  * id 28, entry 0x99e264, priority 10;
  * id 33, entry 0x19b5414, priority 9;
  * id 29 and id 30, task 27's entry, priorities 6 and 3;
  * the idle task, id 108, priority 15.
* Upstream a private upstream change (merged 2026-12-19) lowers the calling task one level below the X70's record dispatcher while EXR II
  passes compute. On the X70 the passes run at the dispatcher's own priority, and its message pool filled while it
  waited (1.86 s chain). **Reference only.** The X100T's record dispatcher task and its priority are not identified in
  M84, so the X70 premise was not verified here and nothing was ported.

## 2. Starvation

* Every M84 every-effect capture wrote its JPEG: one shot, three shots, ULTRAFINE and FINE+RAW.
* No stock task's stack guard broke.
* Stock tasks' stack use is unchanged by the mod, except tasks 1, 33 and 43 by up to 256 B.
* M83's every-effect qualification showed no halt.

This is consistent with no starvation on the measured paths. It is not a measurement of ready-wait time.
\a private upstream change's ready-wait check (longest UI wait < 100 ms with a chain ≥ 500 ms) has no X100T equivalent yet: **UNEXERCISED**.

## 3. Remaining condition

1. Identify the X100T record dispatcher task.
2. Measure its longest ready wait during an every-effect capture from kernel state (passive TRACE of the running task
   id).
3. Only if it waits longer than its queue tolerates, consider a defer, and qualify it alone.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
