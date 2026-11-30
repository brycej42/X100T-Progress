# X100T milestone 14: DMA descriptor analysis (overview)

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Overview and method for the DMA work; details in `X100T_M14_NAND_DMA.md` and `X100T_M14_SD_JPEG_DMA.md`. Data `reports/m14_dma_intervals.json`. **No physical DMA behavior invented. No camera.**

## Method

For every descriptor field, a classification was allowed only with: direct construction code, consumer code, a value transformation, or controlled emulator evidence. An address-like field was **not** called a pointer by pattern alone — only where a consumer dereferences it. The emulator was used only to confirm modeled operations, never to exclude a physical master.

## Classifications used

CONFIRMED DMA DESTINATION · CONFIRMED DMA SOURCE · POSSIBLE DMA DESTINATION · POSSIBLE DMA SOURCE · NOT REFERENCED BY ANALYZED DESCRIPTORS · UNKNOWN PHYSICAL MASTER. **"NOT REFERENCED" is never "SAFE."**

## Summary by master

| Master | Source | Destination | Descriptors traced | Candidate `0x4d0000`–`0x640000` |
|---|---|---|---|---|
| NAND read | CONFIRMED aperture `0xfff52400` | caller-supplied buffer | Yes (`0x9b0380`, `0x920a44`, `0x9b30c0`) | POSSIBLE destination (caller-supplied, ≤62 KiB, 32-aligned); none observed |
| SD (SDHCI) | modeled | modeled | No (static) | UNKNOWN PHYSICAL MASTER |
| JPEG / imaging | — | uncached-alias plane | No | UNKNOWN PHYSICAL MASTER |
| Sensor / display / USB | — | — | No (not modeled) | UNKNOWN PHYSICAL MASTER |

## What was established vs not

- **Established**: the NAND DMA channel-acquire, handle-alloc and read-transfer code; the controller MMIO base `0xfff52000`, aperture `0xfff52400`, state table `0xc9fe58`, callback `0x9af4d8`, channels 0–1, and a caller-supplied destination bounded to ≤31 pages / 32-align. SCOPE: static main firmware.
- **Not established**: SD and imaging descriptor formats; whether any master writes the candidate on hardware; scatter/gather for NAND; cache maintenance surrounding each transfer (documented generally in the cache report, not isolated per transfer here).

## Negative controls

The interval/overlap and length checks share the Phase B/C `--self-test` harness (`reports/m14_initialization_map.py`, `reports/m14_allocator_intervals.py`): an oversized length, a misaligned/off-by-one interval and a boundary case are all caught. A swapped DMA direction and a malformed length are host-only checks in the DMA-data assembly (`reports/m14_dma_intervals.json` is hand-verified against the disassembly, not machine-swept, so its fields carry the grades above, not an automated proof).

## Conclusion

Physical DMA ownership of the candidate is **UNKNOWN**. NAND can reach it only via a caller-supplied buffer (bounded, none observed); every other master is UNKNOWN PHYSICAL MASTER. No SAFE classification is assigned.
