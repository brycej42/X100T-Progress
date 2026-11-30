# X100T milestone 15: updated hardware-readiness matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Rebuilt from M15 evidence. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** A physical PASS requires actual physical X100T evidence; static completeness is not a physical PASS.

| Row | M14 status | M15 evidence | Evidence class | M15 status | Remaining blocker | Required physical evidence |
|---|---|---|---|---|---|---|
| X100T boot ROM | BLOCKED | none | — | **BLOCKED** | no ROM | read-only ROM capture |
| DRAM init semantics | UNKNOWN | `+0x200` recheck; label still downgraded | VERIFIED IN FIRMWARE (bytes) | **UNKNOWN** | ROM/board | measured ROM/DRAM |
| Nonpersistent boot/load | BLOCKED | none | — | **BLOCKED** | no ingress | proven ingress |
| Candidate CPU ownership | UNKNOWN | 0/89,492 resolved addrs reach it; 197,476 unresolved | VERIFIED IN FIRMWARE (model) | **UNKNOWN** (stronger negative) | unresolved bases, unmodeled modes | hardware trace |
| Allocator closure | partial | NOT closed; 3 families miss, 2,291 sites unclassified | VERIFIED IN FIRMWARE | **UNKNOWN** (bounded) | full inventory | — (offline) |
| Overlay ownership | VERIFIED (no occupancy) | unchanged | VERIFIED IN FIRMWARE | **NO CONFLICT** (analyzed) | RAW/updater modes | — |
| NAND DMA | UNKNOWN | caller-supplied dest; POSSIBLE candidate | VERIFIED IN FIRMWARE | **UNKNOWN** | hardware-capable set | SoC/DMA data |
| SD DMA | UNKNOWN | controller `0xfff44/48xxx`; caller dest; uncached-aliased | VERIFIED IN FIRMWARE | **UNKNOWN** | hardware-capable set | SoC/DMA data |
| Imaging DMA | UNKNOWN | controllers located; descriptors not decoded | VERIFIED IN FIRMWARE (controllers) | **UNKNOWN** | descriptors + masters | hardware |
| Cache coherency | UNKNOWN | storage DMA uses uncached alias (non-cacheable); code-exec maintenance not exercised | VERIFIED IN FIRMWARE | **UNKNOWN** (for code exec) | real cache | measured CCSIDR + hardware |
| MPU / execution attributes | UNKNOWN | region 0 XN-clear; guards located | VERIFIED IN FIRMWARE | **UNKNOWN** | entry state | hardware |
| Service entry/exit | UNKNOWN | handlers address-validated, session-gated; exit unreviewed | VERIFIED IN FIRMWARE | **UNKNOWN** (hardware) | exit review + session | X100T FF80 session |
| Updater / recovery | UNKNOWN/FAIL-risk | write primitives located; no A/B/journal/rollback; injection BLOCKED | VERIFIED IN FIRMWARE | **UNKNOWN / FAIL-risk** | verify/commit trace + recovery | hardware |
| Host emulator reliability | PARTIAL/open | host-state differential; crash still open | MEASURED HOST RESULT | **FAIL (open defect)** | native stack | — (emulator) |

## Overall verdict

**PHYSICAL TESTING NOT READY.** No row reached PASS. M15 strengthened several negatives (candidate CPU ownership, overlays) and added real X100T evidence (SD controller, uncached-alias DMA coherency, updater write primitives), but every physical-scope row is UNKNOWN or BLOCKED, and the host crash is an open defect. No physical evidence was added, so no physical PASS is manufactured.
