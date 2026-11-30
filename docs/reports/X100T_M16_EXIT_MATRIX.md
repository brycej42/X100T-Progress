# X100T milestone 16: offline exit matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Every major question in exactly one class. Data `reports/m16-prov/exit-matrix.json`. **No camera.**

## OFFLINE-CLOSED (answered by reproducible static/emulator evidence, scoped)

| Question | Evidence |
|---|---|
| Do resolved CPU effective addresses reach the candidate? | **No** — 0 of 68,065; unresolved partitioned into 10 reasons (`X100T_M16_EFFECTIVE_ADDRESS_ANALYSIS.md`). Closed only for the resolved set. |
| Can the allocator-like sites be triaged reproducibly? | **Yes** — 75 counter clusters excluded, 27 possible-allocator clusters identified (`X100T_M16_ALLOCATOR_CLOSURE.md`). |
| Is the SD host controller located in the X100T binary (not X70)? | **Yes** — `0xfff44000`/`0xfff48000`; bit-30 transform VERIFIED; MPU attribute split VERIFIED (`X100T_M16_SD_DMA_ALIAS_MODEL.md`). |
| Which DMA masters exist and where? | NAND/SD/imaging/USB located; NAND/SD destinations caller-supplied (`X100T_M16_DMA_MASTER_MATRIX.md`). |
| What are the updater's erase/program primitives and ABI? | `0x94c958`/`0x94cb28`, block-offset (`X100T_M16_UPDATER_TRANSACTION.md`). |
| Is the boot chain knowable from main firmware, and the `+0x200` byte difference real? | Closed from the loader onward; byte difference reproduced, no semantics (`X100T_M16_BOOT_EVIDENCE_BOUNDARY.md`). |

## OFFLINE-REMAINING (more offline analysis could materially reduce uncertainty)

| Question | Next analysis |
|---|---|
| Register-arithmetic (105,173) and register-indexed (33,849) bases | interval/loop-induction/stride analysis |
| Function-argument (30,417) and call-result (6,047) bases | interprocedural value-set summaries to a fixpoint |
| 2,031 unresolved-global allocator sites; 27 possible-allocator pools | interprocedural global resolution; pool bounding |
| SD/imaging/USB DMA descriptor field roles | descriptor-builder decode |
| Updater verify/metadata/commit, A/B/journal | post-program stage trace |
| BSS-clear loops; overlay load/unload | targeted traces |

## PHYSICAL-BLOCKED (needs information absent from the X100T firmware/emulator)

| Question | Why |
|---|---|
| X100T boot-ROM / DRAM semantics (`+0x200`) | no X100T ROM; board-set |
| Physical alias identity of `A` vs `A\|0x40000000` | SoC address decode, not in firmware |
| Hardware-capable DMA sets; unmodeled masters | SoC/controller data; hardware observation |
| Physical cache under code injection | emulator cacheless; needs measured CCSIDR + hardware |
| Service entry/exit; recovery; updater interruption outcome | needs an X100T session / hardware / faithful updater emulator (unavailable) |
| Per-component host-crash attribution | no native single-component reset or stack (BLOCKED) |

Each item is in exactly one class. No hard analysis problem was parked as PHYSICAL-BLOCKED to avoid it (the four dominant unknown classes are listed under OFFLINE-REMAINING with concrete next steps), and no hardware-only fact was claimed OFFLINE-CLOSED by inference.
