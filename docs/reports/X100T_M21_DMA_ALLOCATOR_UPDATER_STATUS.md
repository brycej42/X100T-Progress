# X100T milestone 21: DMA / cache / allocator / updater status (Gate 8)

*X100T research and development by Bryce Joles.*

2026-11-12. Unresolved hardware boundaries carried forward; M21 does not pretend to close them. **No camera.**

Distinct concepts kept separate (no collapsing): CPU address · transformed CPU alias (SD `|0x40000000`) · descriptor address · bus address · physical RAM identity. Any physical equality remains **UNKNOWN** without SoC-decode evidence; the SD bit-30 transform is NOT converted to a physical-alias fact.

| Boundary | Status |
|---|---|
| DMA/bus-master reachability of candidate | **PHYSICAL-BLOCKED** (NAND/SD caller-supplied dests are not exclusion proof; imaging/USB/display/sensor ownership UNKNOWN) |
| Instruction/data cache execution coherency | **PHYSICAL-BLOCKED** (emulator models no cache) |
| Allocator inventory | **OFFLINE-REMAINING / OPEN** (no allocation family has a reproducible closure proof) |
| Updater verify/commit/metadata/rollback | **UNKNOWN** (erase 0x94c958 / program 0x94cb28 located; not executed) |
| X100T boot-ROM / pre-loader | **PHYSICAL-BLOCKED** (no X100T ROM; X70 ROM is not transferable) |

No emulator result establishes physical DMA exclusion merely because emulator RAM is not written.
