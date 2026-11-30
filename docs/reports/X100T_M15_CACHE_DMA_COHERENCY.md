# X100T milestone 15: cache / DMA coherency

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static CP15 enumeration plus the SD-DMA finding. Data `reports/m15-prov/cache_graph.json`. **The emulator models no physical cache, so no cache correctness claim is promoted from it.** No camera.

## Cache / barrier operations (VERIFIED IN ORIGINAL X100T FIRMWARE)

| Operation | Site(s) |
|---|---|
| SCTLR I/C disable | `0x8a0498` / `0x8a04a0` (DSB/ISB) |
| SCTLR I/C enable | `0x8a04c0` (ICIALLU, whole-D `c15,c5,0`, then enable) |
| Whole clean+invalidate | `0x42634` (before the encoder) |
| By-address DCIMVAC / DCCMVAC / DCCIMVAC / ICIMVAU | 3 sites each |
| Barriers DSB/DMB/ISB | around the above |

## The DMA coherency mechanism is non-cacheable mapping (VERIFIED IN ORIGINAL X100T FIRMWARE)

The decisive new evidence: `storage_read_blocks`/`storage_dma_blocks` set bit `0x40000000` on the buffer descriptor word (`orr r7,r7,#0x40000000` at `0x94cc24`). That is the **uncached alias** (MPU region 1 at `0x40000000` is non-cacheable, `X100T_M14_ARM_CACHE_MPU_CONTRACT.md`). So the storage driver obtains coherency by accessing its DMA buffer through a **non-cacheable mapping**, not by per-transfer clean/invalidate of a cached buffer. This resolves the M14 open question "was per-transfer maintenance found?" for storage: it is **not required**, because the mapping is non-cacheable.

## Per-transfer event model

| Step | Storage DMA (SD/NAND) | Imaging DMA |
|---|---|---|
| CPU prepares buffer | FOUND (caller buffer) | UNKNOWN |
| Clean/writeback before device read | **NOT REQUIRED BY VERIFIED MEMORY ATTRIBUTE** (uncached alias) | UNKNOWN |
| Barrier | UNKNOWN (not isolated per transfer) | UNKNOWN |
| Descriptor / register programming | FOUND (`0xfff44/48xxx`, `0xfff52xxx`) | UNKNOWN |
| DMA kick | FOUND | UNKNOWN |
| Completion | FOUND (gate/poll) | UNKNOWN |
| Invalidate after device write | **NOT REQUIRED BY VERIFIED MEMORY ATTRIBUTE** (uncached alias) | UNKNOWN |
| CPU consume | FOUND | UNKNOWN |

"NOT REQUIRED BY VERIFIED MEMORY ATTRIBUTE" is distinct from "NOT FOUND" and from "bug": the driver relies on the non-cacheable alias, which is a verified memory attribute of MPU region 1.

## Code-execution coherency (the mod-placement question)

| Requirement | Status |
|---|---|
| D-clean-to-PoU + I-invalidate + DSB/ISB before executing written code | stock provides DCCMVAU-class, ICIMVAU/ICIALLU, DSB/ISB (`0x8a04c0`) |
| Exercised against a cache | **NO** — emulator models none |
| Physical correctness for mod code at the candidate | **UNKNOWN** |

A mod placing **executable code** (not a DMA buffer) in the candidate would need the full D-clean/I-invalidate/barrier sequence on hardware; the uncached-alias trick helps DMA buffers, not cached code execution. This stays a physical blocker.

## Negative controls (host-only; `tests/test_m15_controls.py`)

A per-transfer event checker validates a maintenance sequence and must flag: missing clean, missing invalidate, wrong barrier order, maintenance on the wrong range, maintenance ending one cache line early, range-arithmetic overflow, and a wrapper that supplies the missing maintenance (must NOT be flagged). The checker distinguishes these; see the test.

## Conclusion

Storage DMA coherency is explained by the **non-cacheable alias** (FOUND, verified). Imaging DMA coherency is UNKNOWN (descriptors not decoded). Physical cache behavior for executing mod code in the candidate remains UNKNOWN — the emulator cannot establish it. No cache claim is promoted from the cacheless emulator.
