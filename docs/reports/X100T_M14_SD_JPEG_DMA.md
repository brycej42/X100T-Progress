# X100T milestone 14: SD and JPEG/imaging DMA

*FujiMod by Jake Teton-Landis. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware and emulated stock. **No physical DMA exclusion claimed.** Companion to `X100T_M14_NAND_DMA.md`, `X100T_M14_DMA_DESCRIPTOR_ANALYSIS.md`.

## SD controller DMA

| Question | Finding | Grade |
|---|---|---|
| Controller | SDHCI, modeled in the emulator; stock card access runs through it | VERIFIED IN EMULATION |
| Descriptor construction | **Not traced statically this milestone** | UNKNOWN (static main firmware) |
| Source/destination fields | Not isolated | UNKNOWN |
| Candidate reachability | No modeled SD write touched `0x4d0000`–`0x640000` across boot/menu/shot/playback/bracket/power-off | VERIFIED IN EMULATION (absence); physical UNKNOWN |
| Classification | **UNKNOWN PHYSICAL MASTER** for the candidate |

The emulator maps all RAM for DMA, so the absence of a modeled SD write is not evidence that a physical SD DMA master cannot reach the candidate.

## JPEG / imaging DMA

| Question | Finding | Grade |
|---|---|---|
| Developed image plane | addressed through the uncached alias: `0x46a0e7c0` (device view) / `0x6a0e7c0` (warp view) | VERIFIED IN EMULATION |
| Effect working buffers | Grain/Chrome/Halation caches and scratch in the mod image; Halation planes leased from the resource manager (`0x039c4000`+) | VERIFIED (lease) |
| Imaging-engine descriptors | Not traced; the sensor readout, warp and codec engines beyond the models are not observable | UNKNOWN |
| Candidate reachability | No modeled imaging write touched the candidate | VERIFIED IN EMULATION (absence); physical UNKNOWN |
| Classification | **UNKNOWN PHYSICAL MASTER** for the candidate |

## Combined candidate assessment

| Master | Candidate destination? |
|---|---|
| NAND | POSSIBLE (caller-supplied buffer; see `X100T_M14_NAND_DMA.md`) |
| SD | UNKNOWN PHYSICAL MASTER |
| JPEG / imaging | UNKNOWN PHYSICAL MASTER |
| Sensor readout, display scanout, USB bulk | UNKNOWN PHYSICAL MASTER (engines not modeled) |

No master can be assigned CONFIRMED or SAFE for the candidate. Physical DMA ownership of `0x4d0000`–`0x640000` stays a primary blocker (consistent with `X100T_M13_DMA_OWNERSHIP.md`).
