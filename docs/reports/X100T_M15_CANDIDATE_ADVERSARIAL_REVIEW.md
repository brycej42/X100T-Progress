# X100T milestone 15: candidate adversarial review

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Deliberate attempt to invalidate the candidate `0x4d0000`–`0x640000` conclusion using all M15 findings. **Allowed classifications: CONFLICT FOUND / NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS / UNKNOWN / REJECTED. SAFE is not used.** No camera.

## The 13 adversarial questions

| # | Question | Finding | Class |
|---|---|---|---|
| 1 | Can any effective CPU address reach it? | 0 of 89,492 resolved bases reach it; 197,476 unresolved (`X100T_M15_EFFECTIVE_ADDRESS_PROVENANCE.md`) | NO CONFLICT in analyzed paths; residual UNKNOWN |
| 2 | Can an unknown pointer source reach it? | 197,476 unresolved-base accesses; allocator inventory not closed | **UNKNOWN** |
| 3 | Can any allocator family reach it? | three known families cannot; inventory NOT closed (`X100T_M15_ALLOCATOR_CLOSURE.md`) | NO CONFLICT for known; UNKNOWN for the rest |
| 4 | Can NAND DMA reach it by API construction? | caller-supplied destination → POSSIBLE, bounded; none observed | **UNKNOWN** (possible by construction) |
| 5 | Can SD DMA reach it? | caller-supplied, uncached-aliased → POSSIBLE; none observed (`X100T_M15_SD_DMA.md`) | **UNKNOWN** |
| 6 | Can imaging DMA reach it? | descriptors not decoded | **UNKNOWN PHYSICAL MASTER** |
| 7 | Can an overlay reach it? | arena and banks are above it; none occupies/sources it | NO CONFLICT in analyzed paths |
| 8 | Can updater staging/program buffers reach it? | updater programs NAND via caller buffers; staging RAM not located in the candidate | **UNKNOWN** (staging buffer location untraced) |
| 9 | Can boot-ROM behavior use it? | no X100T ROM | **BLOCKED** |
| 10 | Can an unmodeled physical bus master reach it? | sensor/display/codec/USB masters not modeled | **UNKNOWN** |
| 11 | Can cache state make execution there unsafe even without overwrite? | yes in principle — stale-line/coherency unverified; emulator has no cache (`X100T_M15_CACHE_DMA_COHERENCY.md`) | **UNKNOWN** (a real risk) |
| 12 | Can shutdown/recovery/service paths use it? | not modeled | **UNKNOWN** |
| 13 | Does any unsupported operating state invalidate coverage? | RAW, movie, Wi-Fi, service, updater, recovery unmodeled | **UNKNOWN** (coverage is partial) |

## Verdict

**NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS**, with an explicitly large UNKNOWN surround. Milestone 15 strengthened the negative on questions 1, 3 and 7 (resolved effective addresses, known allocators, overlays — none reach it) but **did not** close questions 2, 4, 5, 6, 8, 10, 11, 12, 13, and question 9 is BLOCKED. No finding produced a CONFLICT, and none produced SAFE.

Question 11 deserves emphasis: even with **no writer** reaching the candidate, placing executable mod code there could still be physically unsafe because of **cache coherency** (stale lines, maintenance never exercised against a real cache). "No conflict in analyzed paths" is therefore not "executable-safe".

## Coverage statement (what makes "no conflict" meaningful)

The "NO CONFLICT" applies to: resolved CPU effective addresses (movw/movt, PC-relative, literal-pool, add/sub chains, copies, call arguments — 89,492 resolved), the three characterized allocator families, the overlay arena/banks, and the sentinel-watched modeled emulator states. It does **not** apply to: register-indexed/loaded-pointer bases (197,476), unclassified allocator-like sites (2,291), SD/NAND caller-supplied DMA destinations, imaging DMA, unmodeled bus masters, the boot ROM, or unmodeled operating modes. The candidate stays **NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS — not SAFE, not physically verified.**
