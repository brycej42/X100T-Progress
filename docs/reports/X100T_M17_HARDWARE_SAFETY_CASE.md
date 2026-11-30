# X100T milestone 17: hardware safety case

*X100T research and development by Bryce Joles.*

2026-11-11. 14-row matrix from M17 evidence. **No physical row may PASS from zero static hits, sound NO_OVERLAP proofs, MPU attributes, software alias transforms, emulator execution, host synthetic tests, or related-camera evidence. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

| Row | M17 status | Note |
|---|---|---|
| X100T boot ROM | **BLOCKED** | no ROM |
| DRAM init semantics | **UNKNOWN** | `+0x200` byte diff only |
| Nonpersistent boot/load | **BLOCKED** | no ingress |
| Candidate CPU ownership | **UNKNOWN** | 79,648 proven NO_OVERLAP, 0 definite OVERLAP, 1 MAY_OVERLAP (artifact), 209,007 UNKNOWN |
| Allocator closure | **UNKNOWN** | known pools miss; bucket/clusters unbounded |
| Overlay ownership | **NO CONFLICT** (analyzed) | arena above candidate |
| NAND DMA | **UNKNOWN** | caller-supplied destination |
| SD DMA | **UNKNOWN** | software alias VERIFIED; physical identity UNKNOWN |
| Imaging DMA | **UNKNOWN** | descriptors not decoded |
| Cache coherency | **UNKNOWN** | non-cacheable alias INFERRED; exec coherency unexercised |
| MPU / execution attributes | **UNKNOWN** | attribute split VERIFIED; entry state UNKNOWN |
| Service entry/exit | **UNKNOWN** | exit unreviewed |
| Updater / recovery | **UNKNOWN** | erase/program located; recoverability UNKNOWN |
| Host emulator reliability | **FAIL (open defect)** | component attribution BLOCKED |

## Overall

No row PASS. M17 added a sound per-access NO_OVERLAP proof for 79,648 accesses and found 0 definite candidate overlaps, but that is a static/sound result over analyzed paths — **not** physical X100T evidence. Every physical-scope row is UNKNOWN or BLOCKED; the host crash is an open defect.

## GO/NO-GO

**NO-GO.** Boot ROM, DMA behavior, cache coherency, memory ownership, service lifecycle and recovery remain UNKNOWN/BLOCKED. Sound static analysis and host synthetic controls do not satisfy the physical-authorization rule. No physical testing procedure is provided.
