# X100T milestone 17: candidate adversarial review

*X100T research and development by Bryce Joles.*

2026-11-11. The M17 sound analysis applied to falsify the candidate non-conflict claim. **SAFE is not a verdict. No camera.** Candidate `[0x4d0000, 0x640000)`.

## New sound result

The CFG abstract interpreter (sound 32-bit domain, full byte footprint) over 27,336 functions:

| Class | Records | numerator/denominator |
|---|---|---|
| NO_OVERLAP (proven safe) | 79,648 | 79,648 / 288,656 = 27.59% |
| **definite OVERLAP** | **0** | 0 / 288,656 = 0% |
| **MAY_OVERLAP** | **1** | 1 / 288,656 (over-wide loop-pointer interval `0x9b2560`, imprecision artifact) |
| UNKNOWN (unbounded + capped) | 209,007 | 72.4% |

This is **more precise** than M16: 79,648 accesses now carry a per-access sound NO_OVERLAP proof, and the analysis actively searched for overlaps — finding **0 definite** and **1 may-overlap** that it honestly could not clear (not a real hit, but not falsely cleared either).

## Falsification outcome by vector

| Vector | M17 outcome |
|---|---|
| Resolved CPU effective addresses | 0 definite OVERLAP; 79,648 proven NO_OVERLAP; 1 MAY_OVERLAP (artifact) |
| Unresolved CPU bases | 209,007 UNKNOWN → cannot exclude |
| Allocators | known pools miss; bucket + clusters UNKNOWN |
| NAND/SD DMA | caller-supplied → not excluded |
| Imaging/USB/other masters | UNKNOWN |
| Cache execution hazard | unverified (emulator cacheless) |
| ROM / pre-loader | BLOCKED |

## Verdict

**NO CONFLICT IN ANALYZED PATHS** — not SAFE. No vector produced a definite CONFLICT. One MAY_OVERLAP exists as an imprecision artifact (investigated, benign). The UNKNOWN surround (72.4%) remains large and explicit. The candidate is not downgraded to SAFE and not upgraded to CONFLICT.
