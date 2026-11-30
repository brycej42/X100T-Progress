# X100T milestone 13: hardware safety case

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Formal readiness matrix from this milestone's evidence. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## Verdict scale

PASS (adequate X100T physical evidence) · FAIL (evidence shows it is unsafe) · UNKNOWN (no adequate evidence) · BLOCKED (cannot be obtained without an authorized step not taken) · NOT APPLICABLE.

Rules applied: UNKNOWN is not PASS; EMULATED is not PHYSICALLY VERIFIED; a related camera's PASS is not an X100T PASS; a smaller image is not safe placement; stock emulation is not real ROM behavior; a checksum is not correct physical decompression; an update acknowledgement is not bootability.

## Readiness matrix

| # | Evidence area | Verdict | Best evidence | Why not PASS |
|---|---|---|---|---|
| 1 | Boot mechanism (loader onward) | UNKNOWN for hardware | Loader, CP15, kernels, app entries VERIFIED IN ORIGINAL X100T FIRMWARE; reaches REC in emulator | ROM stages 0–3 UNKNOWN; no X100T hardware boot measured (`X100T_M13_BOOT_CHAIN.md`) |
| 2 | Boot ROM | BLOCKED | No X100T ROM; X70 EXR II ROM captured | X100T ROM not captured (`X100T_M13_BOOT_ROM_EVIDENCE.md`) |
| 3 | Execution memory placement | UNKNOWN | Candidate `0x4d0000`–`0x640000`; stock sets no XN on it | Ownership, DMA, hardware MPU/cache UNKNOWN |
| 4 | Code and data ownership | UNKNOWN | Sentinels clean across modeled modes | Only modeled modes covered; unmodeled engines UNKNOWN |
| 5 | DMA safety | UNKNOWN | No modeled device writes the candidate | Emulator maps all RAM for DMA; physical engines UNKNOWN (`X100T_M13_DMA_OWNERSHIP.md`) |
| 6 | MPU configuration | UNKNOWN for hardware | Loader regions + runtime guards VERIFIED IN FIRMWARE | Entry state from ROM and final map UNKNOWN |
| 7 | Cache behavior | UNKNOWN | Stock maintenance sequence known | Emulator models no cache; geometry/coherence UNKNOWN (`X100T_M13_MPU_CACHE_ANALYSIS.md`) |
| 8 | Firmware integrity / decompression | UNKNOWN for hardware | DAT hash verified; method4 sections decode in emulator | Physical decompression/write not measured; checksum ≠ correctness |
| 9 | Interruption behavior | UNKNOWN | Loader error traps dead-loop | No interruption model run on X100T storage (`X100T_M13_RECOVERY_FAILURE_MATRIX.md`) |
| 10 | Nonpersistent execution | BLOCKED | X70 SD boot exists; X100T has no proven ingress | No X100T code-to-RAM path established (`X100T_M13_SD_BOOT_FEASIBILITY.md`) |
| 11 | Recovery | UNKNOWN / FAIL-risk | X70 recovery done; X100T none | F07/F08/F09 could be unrecoverable without hardware repair |
| 12 | Physical measurement | UNKNOWN | None taken | No X100T hardware operated in this project |
| 13 | Independent verification | UNKNOWN | Single-researcher static/emulator work | No independent review of a hardware claim (none is made) |
| 14 | Emulator host-crash reliability | FAIL (open defect) | Minimal pair `ra0`/`sa0` | Uninterrupted runs crash; not fixed (`X100T_M13_EMULATOR_CRASH_STATUS.md`) |

## Overall readiness verdict

**PHYSICAL TESTING NOT READY.** No row reaches PASS. Rows 2 and 10 are BLOCKED on an X100T ROM capture and a proven nonpersistent ingress; rows 3–9, 11–13 are UNKNOWN for hardware; row 14 is an open emulator defect. The sixteen-film feature work and its byte-identical JPEGs do not bear on any of these rows.

## The critical unresolved questions (ranked)

1. **X100T boot ROM**: contents, entry state, boot-source strap, and whether any external ingress branch exists. (Blocks rows 1, 2, 10.)
2. **DMA ownership** of the candidate execution range. (Blocks rows 3, 5.)
3. **Cache/MPU state** on ROM handoff and real cache geometry. (Blocks rows 6, 7.)
4. **An independent recovery entry** that survives F07/F08/F09. (Blocks row 11.)
5. **Interruption/transaction semantics** of the update path. (Blocks row 9.)

Until questions 1–4 have X100T evidence, physical testing stays not ready regardless of emulator success.
