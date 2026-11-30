# X100T milestone 13: DMA ownership

*FujiMod by Jake Teton-Landis. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware and emulated stock; extends `X100T_DMA_AND_CACHE_RESEARCH.md`. **No claim about physical DMA.** No hardware.

## The core limitation

The emulator maps all guest RAM for DMA (`0x0`–`0x20000000`, the uncached alias `0x40000000`+512 MiB, and small device windows). So **a lack of an emulator DMA write to a region is not evidence that no physical DMA engine writes it.** Every "potential DMA" row below stays UNKNOWN until measured on hardware.

## Evidence by class

| Class | Finding | Grade |
|---|---|---|
| Confirmed DMA source (emulator) | SDHCI reads during card access run through the modeled controller | VERIFIED IN EMULATION (modeled controller only) |
| Confirmed DMA destination (emulator) | The developed image plane is addressed through the uncached alias: `0x46a0e7c0` to devices, `0x6a0e7c0` to the warp | VERIFIED IN EMULATION |
| Potential DMA destination | The candidate gap `0x4d0000`–`0x640000`: no modeled device wrote it across boot/menu/shot/playback/bracket/power-off | VERIFIED IN EMULATION (absence), physical UNKNOWN |
| Unused DMA descriptor field | Descriptor formats/creation not traced statically this milestone | UNKNOWN |
| Unresolved address-like value | Seven MMIO registers with values inside the candidate resolved as packed fields or bit masks, not addresses | INFERRED (`X100T_EXECUTABLE_MEMORY_FORENSICS.md`) |
| Hardware engines absent from the emulator | Sensor readout, display scanout, JPEG/RAW codecs beyond the models, USB bulk | present by necessity; targets not observable | UNKNOWN |

## Candidate assessment

| Candidate | Known CPU writes | Known DMA writes | Potential DMA writes | Observed ownership | Overlap with persistent buffers | Interference likelihood | Blocking unknowns |
|---|---|---|---|---|---|---|---|
| `0x4d0000`–`0x600000` | None by stock | None (emulator) | Any unmodeled engine | None observed | None observed; resource manager lives at `0x039c4000`+ | **UNKNOWN** | Descriptor sources, sensor/codec/display engine targets |
| `0x5a0000` | None by stock | None (emulator) | Same | None | None | **UNKNOWN** | Same |

## NAND/SD transfer code (VERIFIED IN ORIGINAL X100T FIRMWARE)

From `facts.json` `flash`:

- `nand_read_transfer` at `0x9b30c0` (1,568 bytes), page 2,048, 64 pages/block, destination alignment 32, **`max_pages_per_call` 31** (the X70 allows 63 — a concrete per-model difference), lock `0x9bcbd8`-class, timeout 2,000 ms.
- Correction mode `0x9b026c`, correction gate `0x97d758`, completion polling `0x9b27b4`, read command bytes `0x97d2cc`, trigger `0x97d1dc`.
- Transport `exr2-query-heap`; raw-NAND window `0x0`–`0x8000000`.

These are read-path transfers; their DMA descriptors and destination buffers were not traced to a specific RAM range this milestone. Whether any of them can target the candidate gap is **UNKNOWN**.

## Conclusion

**DMA targeting of `0x4d0000`–`0x640000` is unresolved and remains a primary safety blocker.** A CPU instruction trace cannot settle it; only measured hardware DMA (or a complete descriptor-chain static trace plus a hardware check) can. No region is assigned a SAFE DMA classification.
