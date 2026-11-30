# X100T hardware safety case (as of milestone 23)

*X100T research and development by Bryce Joles.*

2026-11-12. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No row PASS from offline work. Columns: status + evidence (firmware/analysis).

| Row | Status | Evidence |
|---|---|---|
| Candidate unwritten by firmware | **UNKNOWN** | effect-level census: 0 definite overlap over 4,966,142 effects, but 4,877,595 UNKNOWN + 3 MAY_OVERLAP remain unexcluded |
| Oracle decoder completeness | **CLOSED (offline)** | M23 cross-check: 0 CAPSTONE_MEM_ONLY — no candidate-relevant memory form missed |
| Candidate-range literals are pointers? | **CLOSED (offline): NO** | 0 of 94 loaded as pointers (93 unaligned, 1 aligned untargeted) |
| No DMA/bus master reaches candidate | **UNKNOWN / PHYSICAL-BLOCKED** | descriptors runtime; no static exclusion |
| X100T boot ROM / pre-loader | **PHYSICAL-BLOCKED** | no X100T ROM; X70 ROM not transferable |
| Physical DRAM decode / aliasing | **PHYSICAL-BLOCKED** | SD bit-30 software transform ≠ physical alias |
| Interrupt / external writers | **OPEN / UNKNOWN** | not enumerable offline |
| Instruction/data cache coherency | **PHYSICAL-BLOCKED** | emulator models no cache; per-region I-cache invalidation unverified |
| Updater recovery / rollback | **UNKNOWN** | commit/rollback path not executed |
| Service entry/exit | **UNKNOWN** | — |
| FujiMod features hardware-verified | **NONE** | upstream X100T all "Not yet"/"Needs an owner"; ours EMULATOR_ONLY at most |
| Three MAY_OVERLAP (0x9B2560/0xBC860C/0x10AA438) | **MAY_OVERLAP** | preserved at site and effect level; pointer intervals could hit the region |

## Rows that moved to CLOSED (offline) in M23
Two analysis questions closed OFFLINE with evidence: (1) decoder completeness (0 missed forms), (2) candidate-range literals are not pointers. **No PHYSICAL row changed**; physical readiness is unchanged.

## Verdict
**GO/NO-GO: NO-GO.** Offline closure of analysis questions does not create physical safety; DMA, cache, boot-ROM and the UNKNOWN/MAY effects keep the candidate unverified on hardware.

## Update 2026-11-12, milestone 24
Two analysis rows reinforced OFFLINE-CLOSED with data-flow proof: (1) ORACLE_ONLY set is data-as-code (92% non-AL condition); (2) candidate-range constants form NO pointer (0 of 94 PC-loaded; 4 movw/movt constructions all non-pointer: cmp/stored-data/mask). No PHYSICAL row changed; DMA/cache/boot-ROM/alias remain PHYSICAL-BLOCKED; mutable write-set OFFLINE-REMAINING. **GO/NO-GO: NO-GO.**
