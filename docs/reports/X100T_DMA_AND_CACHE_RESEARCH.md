# X100T DMA and cache research

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. Static analysis and emulated unmodified stock. **No claim about physical DMA or caches.** Companion to `X100T_EXECUTABLE_MEMORY_FORENSICS.md`.

## DMA

| Question | Finding | Grade |
|---|---|---|
| What the emulator lets DMA reach | One static map at REC, after the menu, during and after a shot, unchanged: `0x0`–`0x20000000` (RAM, two windows), `0x40000000`+512 MiB (uncached alias of RAM), small windows at `0x3fff0000`, `0x7fff0000`, `0x80000000`, `0xfff00000` (`reports/memory-forensics/d1/dma.json`) | VERIFIED IN EMULATION, but it is **emulator configuration**: any modeled engine may address the candidate |
| Writes to the candidates by modeled devices | None: sentinels in `0x4d0000`–`0x600000` unchanged through boot, menu, photo, playback, bracket and power-off in 13 languages | VERIFIED IN EMULATION (`X100T_MEMORY_SAFETY.md`) |
| Register values that look like addresses inside the candidates | Seven; all resolved as packed fields or bit masks | INFERRED (`X100T_EXECUTABLE_MEMORY_FORENSICS.md`) |
| Uncached addressing for device buffers | The developed plane goes to devices at `0x46a0e7c0` and to the warp at `0x6a0e7c0` | VERIFIED IN EMULATION |
| Descriptor formats and creation paths | Not traced statically this milestone | UNKNOWN |
| SD controller transfers | SDHCI modeled; card faults injected this milestone ran through stock's recovery (`X100T_STORAGE_FAULT_QUALIFICATION.md`) | VERIFIED IN EMULATION for the modeled controller |
| Engines the emulator does not model | Present on hardware by necessity (sensor readout, display, codecs beyond the models); their targets are not observable here | UNKNOWN |

Conclusion: **DMA targeting of `0x4d0000`–`0x640000` is unresolved.** A CPU trace cannot settle it.

## Cache

| Item | Finding | Grade |
|---|---|---|
| Cache enable and disable | `0x8a0498`/`0x8a04a0` clear SCTLR I (`0x1000`) or C (`0x4`) with DSB/ISB; `0x8a04c0` sets them, invalidating the I-cache (ICIALLU) and, for C, the whole D-cache by the Cortex-R4 `c15,c5,0` before enabling | VERIFIED IN STOCK FIRMWARE |
| Maintenance by address | DCIMVAC, DCCMVAC, DCCIMVAC, ICIMVAU, three sites each | VERIFIED IN STOCK FIRMWARE (`reports/memory-forensics/cp15.json`) |
| Set/way and whole-cache | Stock whole-cache clean and invalidate at `0x42634` used before the encoder; conditional set/way code present | VERIFIED IN STOCK FIRMWARE (`X100T_CACHE_STRATEGY.md`) |
| Cache geometry | CCSIDR read 3 times; the emulator answers 0 | VERIFIED IN STOCK FIRMWARE (reads); hardware value UNKNOWN |
| Emulator cache model | None: stale-line effects cannot appear | VERIFIED IN EMULATION (absence) |
| Code written by data stores then executed | On hardware needs D-clean to the point of unification and I-invalidate; stock provides DCCMVAU-class and ICIMVAU/ICIALLU operations | INFERRED requirement; not exercised |
| Per-core effects | Second core's state and cache are not modeled | UNKNOWN |

## Emulation versus hardware

| Emulation shows | Hardware still needs |
|---|---|
| Stock's MPU writes and their values | Entry state from ROM; whether anything else changes them |
| Code at `0x5a0000` executes after stock's MPU setup | XN and AP on the device; behavior of unmodeled faults |
| No modeled device writes the candidates | Every unmodeled DMA engine |
| Cache maintenance runs without effect | Real stale lines, write-back timing, coherence with DMA |
