# X100T milestone 14: allocator and pool contracts

*FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Synthesis of the dynamic-memory systems established in prior milestones plus a Phase C reachability check. Script `reports/m14_allocator_intervals.py` (+ `--self-test`); data `reports/m14_allocator_intervals.json`, `reports/m14_allocator_calls.csv`. **No camera. Not an exhaustive allocator inventory — unlisted pools are UNKNOWN.** Addresses are runtime CPU addresses.

## Distinct dynamic-memory systems (identified by behavior, not by name)

| Allocator | Backing interval | Grows | Metadata | Granularity | Failure result | Grade | Source |
|---|---|---|---|---|---|---|---|
| dlmalloc-style heap | `0xdd2b00` (break) → `0xf52b00` (limit) | up | break pointer | byte, 8-align | returns 0 / assert | VERIFIED IN ORIGINAL X100T FIRMWARE | `X100T_MEMORY_SAFETY.md` |
| Image-resource manager | from `0x039c4000`, up to `0x1ff4aa60` | up | bank table | bank/slot | lease refused | VERIFIED IN ORIGINAL X100T FIRMWARE | `X100T_MEMORY_LEASE.md`, `research/mod-region.md` |
| Resource lease (group `0x22`) | selected set at `0x180f700` | slot | semaphore + bitmap + registry | pass-lifetime slots | check < 0, skip | VERIFIED IN EMULATION | `X100T_M11_RESOURCE_LEASE_CONTRACT.md` |

The heap and resource manager are **upward-growing** allocators: they can only occupy `[base, limit)`. The lease is a **slot** allocator over a registry (90 slots surveyed; the mod uses slots 0–1 of group `0x22`).

## Adversarial reachability of the candidate `0x4d0000`–`0x640000`

| Question | Answer |
|---|---|
| Can any allocator backing interval reach it? | **No** for the three known allocators: every base is **above** `0x640000` (`0xdd2b00`, `0x039c4000`, `0x180f700`), and upward allocators cannot grow downward below their base (`reaches_candidate: false`/`null`). |
| Can an allocation-size calculation cross into it? | Not for an upward allocator growing from a base above the candidate; a size only extends *upward*. A downward-growing stack could in principle, but **no stack base is located for X100T** (UNKNOWN). |
| Can a pool grow into it? | The heap limit is `0xf52b00`; it grows away from the candidate. The resource manager starts far above. No growth path toward the candidate is known. |
| Can a failure/recovery path use an alternate pool below the candidate? | UNKNOWN — recovery/updater allocation is not modeled. |
| Can an overlay manager source memory from it? | The overlay arena is `0x1980000`+ (above). No overlay source in the candidate is known. See `X100T_M14_OVERLAY_AND_LOADABLE_MODULE_LIFETIMES.md`. |

The lease base literal `0x180f700` is confirmed present as a constructed constant in code; the heap break is a runtime variable, not a literal (expected).

## Negative controls (all caught; `--self-test`)

| Control | Expected | Result |
|---|---|---|
| Heap (base `0xdd2b00`) vs candidate | does not reach | caught |
| Hypothetical allocator based at `0x500000` (inside) | **reaches** (detector not blind) | caught |
| Allocator based exactly at `0x640000` | does not reach (boundary) | caught |

## Limits (stated honestly)

- This is **not** a complete allocator inventory. Task-stack allocators, DMA-aligned allocators and any additional fixed-block pools are **UNKNOWN**; the milestone's falsification questions are answered only for the three catalogued systems.
- High-water marks from modeled runs (`X100T_MEMORY_SAFETY.md` sentinels) are not physical maxima.
- No allocator analysis lowers the candidate's physical-safety classification: it stays **UNKNOWN PHYSICAL SAFETY**. The absence of a reachable allocator is a negative observation, not an ownership proof.
