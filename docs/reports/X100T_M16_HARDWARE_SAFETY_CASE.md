# X100T milestone 16: hardware safety case

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. The 14-row readiness matrix, rebuilt from M16 evidence. **No physical row may become PASS from zero static matches, emulator execution, related-camera behavior, an inferred alias, or a candidate range lacking known references. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

| Row | M16 status | Evidence | Blocker |
|---|---|---|---|
| X100T boot ROM | **BLOCKED** | none | no ROM |
| DRAM init semantics | **UNKNOWN** | `+0x200` byte difference (no semantics) | ROM/board |
| Nonpersistent boot/load | **BLOCKED** | none | no ingress |
| Candidate CPU ownership | **UNKNOWN** | 0/68,065 resolved reach it; 218,903 unresolved categorized | unresolved bases, unmodeled modes |
| Allocator closure | **UNKNOWN** | triaged; 27 possible clusters + 2,031 unresolved-global sites | not bounded |
| Overlay ownership | **NO CONFLICT** (analyzed) | arena above candidate | RAW/updater modes |
| NAND DMA | **UNKNOWN** | caller-supplied destination | hardware-capable set |
| SD DMA | **UNKNOWN** | controller located; caller-supplied; alias INFERRED | physical alias/coherency |
| Imaging DMA | **UNKNOWN** | controller located; descriptors not decoded | descriptors + masters |
| Cache coherency | **UNKNOWN** | storage uses non-cacheable alias (INFERRED); exec coherency unexercised | real cache |
| MPU / execution attributes | **UNKNOWN** | loader region 0 XN-clear, cacheable; attribute split VERIFIED | entry state |
| Service entry/exit | **UNKNOWN** | handlers validated, session-gated; exit unreviewed | X100T session |
| Updater / recovery | **UNKNOWN / FAIL-risk** | erase/program located; verify/commit/A-B UNKNOWN; injection BLOCKED | recovery path |
| Host emulator reliability | **FAIL (open defect)** | component attribution BLOCKED | native stack |

## Overall

**PHYSICAL TESTING NOT READY.** No row is PASS. M16 added real X100T evidence (SD controller, MPU attribute split, DMA master locations, updater primitives, a categorized effective-address negative) and tightened several negatives, but every physical-scope row is UNKNOWN or BLOCKED and the host crash is an open defect. No physical evidence was added, so no physical PASS is manufactured. Any PASS would require physical X100T evidence that does not exist.

## GO/NO-GO

Is there sufficient verified X100T-specific **physical** evidence to authorize physical execution? **NO-GO.** Boot ROM, DMA behavior, cache coherency, memory ownership, service lifecycle and recovery remain UNKNOWN/BLOCKED. Static analysis, emulator behavior, related-camera behavior and absence of detected conflicts do not satisfy the rule. No physical testing procedure is provided.
