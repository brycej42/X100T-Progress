# X100T milestone 15: imaging DMA

*FujiMod by Jake Teton-Landis. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-11. Located from X100T firmware; traced independently of SD/NAND. Data `reports/m15-prov/dma_map.json`. **No camera. No hardware block assumed until located in X100T firmware.**

## Controllers located (VERIFIED IN ORIGINAL X100T FIRMWARE)

| MMIO page | Constructed refs | Likely role |
|---|---|---|
| `0xfff53000` | 27 | imaging/pipeline controller (adjacent to NAND `0xfff52000`) |
| `0xfff54000` / `0xfff55000` | 4 / 10 | USB core / PHY (matches the EXR II USB core/PHY, now confirmed in X100T) |
| `0xfff5f000` | 5 | pipeline-adjacent |

These pages are confirmed as constructed MMIO constants in the X100T binary. Their exact register semantics were **not** decoded this milestone.

## What is known about imaging-path memory (carried + new)

| Item | Finding | Grade |
|---|---|---|
| Developed image plane | addressed via the uncached alias `0x46a0e7c0` (device) / `0x6a0e7c0` (warp) | VERIFIED IN EMULATION |
| Effect buffers | caches/scratch in the mod image; Halation planes leased from `0x039c4000`+ | VERIFIED (lease) |
| SD/storage DMA uses the uncached alias | bit `0x40000000` OR-ed into the descriptor (`X100T_M15_SD_DMA.md`) | VERIFIED IN FIRMWARE — suggests imaging DMA likely does too (INFERRED, not proven) |
| Imaging descriptor construction, source/dest, stride, format | **not traced** | UNKNOWN |
| Completion path, cache maintenance, lifetime | **not traced** | UNKNOWN |

## Can any imaging path target the candidate?

**UNKNOWN PHYSICAL MASTER.** No imaging descriptor was decoded, so neither a permitted nor a hardware-capable destination interval can be stated. The emulator showed no imaging write into the candidate across modeled capture (`X100T_MEMORY_SAFETY.md` sentinels), but that is modeled-path evidence only and does not exclude an unmodeled engine. X70/EXR II imaging code is comparative evidence only and was not substituted.

## Conclusion

The imaging controllers are located; their DMA descriptor semantics are **BLOCKED on deeper decode / hardware data**. The candidate's exposure to imaging DMA stays **UNKNOWN PHYSICAL MASTER** — a primary blocker, unchanged from M13/M14.
