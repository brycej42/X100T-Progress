# X100T M85 — B-28 repair, task-stack margins and repeated cycles

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. Approved emulator, proposed default image (306,428 B, Thumb-2 for the four management files, playback hooks
on). Tools: `reports/m85_tools/stack_runs.py` (runs and measure), `reports/m85_tools/stress.py` (counters). Results:
`reports/m85-prov/stack/high-water.json` and `reports/m85-prov/stress/summary.json`.

## 1. Method (passive)

Stock fills each task stack with the task's id byte at creation and checks only its lowest 16 bytes. After a run, the
id bytes still intact above a stack's base are the part nothing has written since boot. That gives the high-water
mark, with IRQ frames pushed onto that task's stack included. Every task stack (0xD65300–0xDB3B00) is read once after
the run. Nothing is written or fed back. Task bounds come from the kernel's creation records (M84, m84-stk-tasks2).

The entry SP cross-check holds: task 27's pass entry SP is 0xD7E9C8 (M82). Its lowest written byte in effect runs is
0xD7E428, 1,440 B below the entry SP and 1,320 B above the base.

## 2. B-28 repaired (FILM SIM BKT); RAW CONVERSION route still stops

M84's routes failed because they inherited two flags from M83's every-effect drive:

* `--chart`, which waits for a third warp-source write that a bracket press never makes;
* a missing `--face-empty`, the empty face result bracket frames wait for.

M85 drops `--chart` for every run and feeds the camera-side scene (`--film-scene 1`). It adds `--face-empty` to the
bracket and continuous runs, and a card budget to all runs.

| Workflow | Result |
|---|---|
| FILM SIM BKT | **completes**: 3 JPEGs, 3 passes |
| DR BKT | **completes**: 3 JPEGs, 3 passes |
| CONTINUOUS | **completes**: 2 JPEGs, 0 passes (the burst-frame rule) |
| RAW CONVERSION in the approved runner | **still stops**, with and without effects (`m85-stk-rawconv-plain`): "JPEG marker prefix is invalid" from the emulator's JPEG decoder (`emulator-exr2-codecs` jpeg/decoder.rs, `complete_jpeg`) during playback |

The stopped RAW CONVERSION runs are preserved: `m59-experimental/m85/attempts/stack-rawconv-card-budget` and
`stack-rawconv-marker`. RAW CONVERSION is measured on the experimental runner instead (section 4).

**B-28 is RESOLVED for FILM SIM BKT.** Its RAW CONVERSION half remains open as a harness route (approved runner).

## 3. Task 27 (the still pass's owner)

Task 27: entry 0x982104, priority 9, stack [0xD7DF00, 0xD7EB00), 3,072 B.

| Run (approved emulator) | JPEGs | Passes | Task 27 used | Margin | Guard |
|---|---:|---:|---:|---:|---|
| stock boot (experimental, stage A) | — | — | 236 B | 2,836 B | intact |
| stock shot (experimental, stage A) | 1 | — | 496 B | 2,576 B | intact |
| every effect, FINE L 3:2 | 1 | 1 | 1,752 B | 1,320 B | intact |
| ULTRAFINE | 1 | 1 | 1,752 B | 1,320 B | intact |
| FINE+RAW (RAW+JPEG) | 1 | 1 | 1,752 B | 1,320 B | intact |
| FILM SIM BKT | 3 | 3 | 1,752 B | 1,320 B | intact |
| DR BKT | 3 | 3 | 1,752 B | 1,320 B | intact |
| CONTINUOUS (shutter held 1.5 s) | 2 | 0 | 496 B | 2,576 B | intact |
| three single shots | 3 | 3 | 1,752 B | 1,320 B | intact |
| three FILM SIM BKT presses (stacked) | 9 | 9 | 1,752 B | 1,320 B | intact |
| every effect, -Oz candidate | 1 | 1 | 1,752 B | 1,320 B | intact |
| FILM SIM BKT, -Oz candidate | 3 | 3 | 1,752 B | 1,320 B | intact |

**The established figures are preserved:** task 27, priority 9, 3,072 B, stock 496 B, all effects 1,752 B, margin
1,320 B. Every measured effect workflow peaks at exactly 1,752 B. CONTINUOUS stays at stock's 496 B because the mod
skips passes on burst frames (`x100t_still_effects.c`, "burst frames record without passes"). The 1,320 B margin
covers only the workflows in this table. **It is not extended to RAW CONVERSION with effects, which is unmeasured on
task 27.**

**Bracket task owner:** task 27 for FILM SIM BKT and DR BKT. It is the only task whose high-water moves from 496 to
1,752 B, as in the single shot.

## 4. RAW CONVERSION task owner

On the experimental runner (`m85-bc-b10/b11-rawconv`, M81's route), every task stack is peeked after the conversion. The
result is in X100T_M85_BUILD11.md section 4. The approved runner cannot reach it (section 2).

**Result (DEVELOPMENT-ONLY: experimental build 11, default plan, no effect enabled):** task 27 stays at 496 B, so RAW CONVERSION does not develop on
the still-pass task. Task 29 (the same entry 0x982104, priority 6, 3,072 B) grows from 236 to 452 B and is the
candidate owner; tasks 4 and 12 grow most overall. A conversion with effects is unmeasured, so no margin is claimed for it.

## 5. Lowest margin, IRQ and other tasks

* **Lowest margin of any task:** task 110 (entry 0x9417e0, priority 1, 1,024 B) at 344 B. It is stock's own: 680 B used
  at stock boot and in every run, unchanged by the mod.
* **IRQ:** these figures include IRQ frames taken on each task's stack. The IRQ-mode stack itself is not part of the
  task area and was **not measured**. Task and IRQ stacks are therefore not separated beyond that.
* Other tasks (1, 3, 9, 11) show more use in approved-runner workflows than in the experimental stock shot. The two
  runners drive different menus and input, so that difference is not attributed to the mod. All guards stay intact.

## 6. Repeated cycles (section 8 of the prompt)

`stress.py` reads the mod's own counters after each run:

| Run | Entered / exited | Lease acquire / release | Lease skips | Pass starts |
|---|---|---|---:|---:|
| three single shots | 3 / 3 | 3 / 3 | 0 | 9 |
| three FILM SIM BKT presses | 9 / 9 | 9 / 9 | 0 | 27 |
| DR BKT | 3 / 3 | 3 / 3 | 0 | 9 |
| CONTINUOUS | 0 / 0 | 0 / 0 | 0 | 6 |

* **Balanced:** no leaked pass or scratch lease.
* **Allocation failures:** none (0 lease skips).
* **Faults:** no runner failure in these runs. Each log shows only the host's code-buffer commit; handled faults are
  counted in the final regression.
* **Files:** every JPEG completed.
* **Stack:** no high-water growth from one cycle to three.

**Not measured:** main_ui ready-wait (a private upstream change's measure), UI response time, and host memory growth. **Starvation is
therefore PARTIAL on the X100T:** no halt, guard break or failed write, but ready-wait time is unmeasured. Upstream a private upstream change's priority defer answers an X70 failure. No X100T failure is
proven, so no priority was changed. a private upstream change's leases and a private upstream change's planned spare memory are not adopted: no upstream
spare-memory address is used, and a private upstream change is an X70 guide only.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
