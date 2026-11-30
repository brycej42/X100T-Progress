# X100T milestone 16: candidate adversarial review

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Combine all M16 evidence and try to falsify the non-conflict claim, interval by interval. **SAFE is not an allowed verdict. No camera.** Data `reports/m16-prov/candidate-intervals.json`.

## Interval-by-interval table

| Interval | Known CPU | Possible CPU | Allocator | DMA | Overlay | Cache attr | Exec attr | Unmodeled mode | ROM dep | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `0x4d0000`–`0x5a0000` | none resolved | UNKNOWN (218,903 unresolved bases) | none known; 27 possible clusters UNKNOWN | POSSIBLE (NAND/SD caller-supplied) | none | cacheable (VERIFIED) | XN-clear (loader); hw UNKNOWN | RAW/service/updater UNKNOWN | pre-loader BLOCKED | **NO CONFLICT IN ANALYZED PATHS** |
| `0x5a0000`–`0x600000` | none resolved | UNKNOWN | same | POSSIBLE | none | cacheable | XN-clear; hw UNKNOWN | UNKNOWN | BLOCKED | **NO CONFLICT IN ANALYZED PATHS** |
| `0x600000`–`0x640000` | none resolved | UNKNOWN | same | POSSIBLE | none | cacheable | XN-clear; hw UNKNOWN | UNKNOWN | BLOCKED | **NO CONFLICT IN ANALYZED PATHS** |

Evidence is uniform across the three subintervals; none shows a CONFLICT, and all share the same UNKNOWN surround. The subregions were examined separately (per the mandate not to issue one blanket verdict) and found materially identical.

## Falsification attempts and their outcomes

| Vector | Outcome |
|---|---|
| Resolved effective addresses | 0 of 68,065 reach it (`X100T_M16_EFFECTIVE_ADDRESS_ANALYSIS.md`) → no conflict in analyzed paths |
| Unresolved CPU bases | 218,903 remain UNKNOWN (register-arithmetic, indexed, argument, loaded) → **cannot exclude** |
| Pointer tables / indirect calls | not exhaustively resolved → UNKNOWN |
| Task / interrupt roots | share regions; arg-context UNRESOLVED → UNKNOWN |
| Allocators | 3 known miss; 27 possible clusters + 2,031 unresolved-global sites UNKNOWN |
| Overlays | arena above the candidate → no conflict |
| NAND DMA | caller-supplied destination → POSSIBLE |
| SD DMA | caller-supplied, uncached-aliased → POSSIBLE |
| Imaging / USB DMA | descriptors not decoded → UNKNOWN |
| Other masters (display/sensor) | not located → UNKNOWN |
| Updater buffers | program uses caller buffers; staging RAM location untraced → UNKNOWN |
| Runtime-derived pointers | the 218,903 unresolved class → UNKNOWN |
| Cache execution hazard | mod code execution coherency never exercised → UNKNOWN (a real risk even with no writer) |
| ROM dependency | pre-loader behavior BLOCKED |

## Verdict

**NO CONFLICT IN ANALYZED PATHS** for every subinterval — **not SAFE, not physically verified.** No vector produced a CONFLICT; many produced UNKNOWN; the ROM dependency is BLOCKED. The non-conflict claim survived the M16 falsification attempt but its UNKNOWN surround is large and explicit (dominated by the 218,903 unresolved CPU bases and the undecoded DMA masters). Execution safety in the candidate is additionally gated by the unverified cache-coherency requirement, independent of any writer.
