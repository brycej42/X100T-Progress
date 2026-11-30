# X100T milestone 22: memory safety — DMA, allocator, cache, points-to

*X100T research and development by Bryce Joles.*

2026-11-12. Continuation of M21 adversarial static analysis. **No camera.** Data: `reports/m22-prov/memory_safety.json`.

## DMA controllers and descriptors

| Controller | MMIO base | Literal-pool refs in image |
|---|---|---|
| NAND | 0xFFF52000 | 1 |
| SD | 0xFFF44000 / 0xFFF48000 | 1 / 0 |
| Imaging | 0xFFF53000 | 0 |
| USB | 0xFFF54000 / 0xFFF55000 | 0 / 0 |

MMIO bases appear rarely as 4-byte literals because drivers build them with movw/movt split immediates (located in M15/M16), not literal pools — the literal counts undercount references. **Descriptor contents (size/source/dest/flags) are RUNTIME memory, not in the static image**; destinations are caller-supplied. No static path is proven to force a DMA destination into the candidate, and none proven to exclude it → candidate DMA reachability **UNKNOWN (PHYSICAL-BLOCKED)**. Descriptor-decoding logic is exercised on crafted examples in tests; the firmware's concrete descriptors are not statically present.

## Candidate-range literals

The values 0x4d0000 / 0x5a0000 occur **94 times** as 4-byte LE constants in the image. Per M14 these are masks/sizes/offsets, **NOT proven pointers** into the candidate; a range-valued constant is not a write. No static code is proven to construct a pointer into the candidate.

## SD bit-30 alias

`|0x40000000` non-cache alias: software transform + MPU attribute split VERIFIED; physical alias identity UNKNOWN/BLOCKED (SoC decode). NOT converted to a physical-alias fact.

## Cache

Core-R4F requires explicit clean/invalidate before executing code in a region; the emulator models no cache (CCSIDR 0). Even a region with no known writes is **UNVERIFIED for code execution** without I-cache invalidation → PHYSICAL-BLOCKED.

## Allocator / overlay

No allocation family has a reproducible closure proof. A range unused in the analyzed P-mode paths is **not** proven unused across startup/playback/overlay modes. Any dynamic allocation into the candidate remains possible → UNKNOWN (not safe).

## Points-to

Immutable-firmware points-to resolves loads from EXACT read-only bases. Mutable-global points-to stays bounded: EXACT only when a movw/movt or add-chain proves the base; else TOP. Algebraic narrowing (e.g. `(x&0xFFFFFFE0)+0x40`) is handled conservatively by the interval domain's AND/ADD (never widening to a stronger NO_OVERLAP). Full mutable points-to **OFFLINE-REMAINING**.

## Conclusion
No new PASS. Candidate DMA/allocator/cache reachability UNKNOWN or PHYSICAL-BLOCKED.
