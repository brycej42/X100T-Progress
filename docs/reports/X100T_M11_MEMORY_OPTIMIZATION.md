# X100T milestone 11: memory optimization

*Grain and Color Chrome by Taylor Chapman; FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. **No buffer was relocated this milestone.** This report says why, and what the numbers are. Lifetimes: `X100T_M11_BUFFER_LIFETIME_ANALYSIS.md`; lease contract: `X100T_M11_RESOURCE_LEASE_CONTRACT.md`.

## Footprint (MEASURED HOST RESULT)

| Measure | Milestone 10 | Milestone 11 |
|---|---|---|
| Executable image (`.text` incl. constants) | 66,464 | 66,464 (+0: only a constant changed) |
| Initialized data | 12 | 12 |
| Zero buffers in the image | 203,520 | 203,520 |
| Loaded image | 270,016 | 270,016 |
| Allocation | 327,680 | 327,680 |
| Remaining | 57,664 | 57,664 |
| Peak lease use per pass | Halation planes only: up to about 2.4 MB of one 2,466,592-byte group `0x22` slot | Same |

## Why nothing moved

| Candidate | Bytes | Decision |
|---|---|---|
| `canvas` | 30,720 | Contract allows a per-pass lease; would need a lease during template builds. Not done: the grain code is Taylor's and keeps it static; the change touches his rendering path, and the image saving does not change RAM use (the bytes move to a stock slot) |
| `lanes` | 12,288 | Same |
| Chrome tables, Halation tables, grain caches | 148,180 | **Not allowed** by the contract: they must survive between shots, and a lease ends with its pass. Rebuilding every shot would trade image bytes for unmeasured per-shot time |
| Parser buffers | 10,240 | Used at load, outside any pass; no lease applies |

A relocation of `canvas` and `lanes` would cut the image by 43,008 bytes (to 226,976) but would not reduce live RAM: the same bytes would come from group `0x22` during each pass, beside Halation's planes. The milestone asks not to claim a reduction when only the bookkeeping moves, and the visible-rendering risk of editing the grain path was not worth that.

## What would be a real reduction

Generating the grain patterns and the Chrome and Halation tables into the lease each pass, if the rebuild time per shot is acceptable: the image's zero buffers would drop to about 12 KB. Needs a timing measurement first. Then the executable placement question narrows to about 66 KB of code and 12 KB of state.

## Image equivalence

No relocation, so no rendering changed. The milestone 11 image differs from milestone 10 only in `MAX_SCANNED`; card-film and effect outputs were compared on the new image (`X100T_M11_STRESS_TEST_RESULTS.md`, `X100T_MILESTONE11_TEST_REPORT.md`).
