# X100T milestone 16: allocator closure (triage)

*FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Reproducible clustering pipeline, not a manual review. Script `reports/m16_allocator_triage.py` (+ `--self-test`); data `reports/m16-prov/allocator-sites.jsonl`, `allocator-clusters.json`. Hash-checked image. **X100T BINARY VERIFIED for the structure. No camera.**

## Pipeline

Each allocator-like site (`ldr rX,[g]` … add/sub rX … `str rX,[g]`) is featured by: the mutated global `g` (resolved from its pc-literal / movw-movt where possible), the delta kind (`+1/2/4` → counter, else pointer-like), whether `rX` is returned in r0, and whether a nearby `and` (alignment) appears. Sites are **clustered by the global they mutate**; each cluster gets an obligation. Inspectable features only — no opaque clustering.

## Result

| Measure | Value |
|---|---|
| Allocator-like sites | 2,270 (M15 reported 2,291; reproduced within decode variance) |
| Clusters (by mutated global) | 102 |
| NOT_ALLOCATOR (counter/index, no pointer) | 75 clusters |
| POSSIBLE_ALLOCATOR (pointer-like / returns pointer) | 27 clusters |
| KNOWN_POOL | 0 (the 3 known pools use different code; their globals did not resolve here) |
| UNKNOWN | 0 |

The triage **reduces** the 2,270 undifferentiated sites to **27 clusters that could be allocators**; the other 75 clusters are counters/indices (no pointer return, small fixed delta).

## The dominant cluster is unresolved globals

| Cluster (global) | Sites | Returns ptr | Pointer-like | Note |
|---|---|---|---|---|
| **unresolved-global** | **2,031** | 0 | 1,151 | global address not resolvable in an 8-instruction window — the largest UNKNOWN bucket |
| `0x162d688`, `0x1605cbc`, `0x15308a4`, `0x15e3a80`, … | 3–24 each | 0 | few | RAM-data globals, bump-advanced |
| `0xc97028` | 5 | **1** | 1 | returns a pointer (unit-4 data global) — review first |
| `0xfff00e48` | 5 | 0 | 5 | **MMIO** (NAND handle table `0xfff00e00`), not an allocator |
| `0x40d02780` | 2 | 0 | 2 | uncached-alias address, not a pool |

So most sites (2,031) have an **unresolvable** backing global, and the handful with resolved globals are RAM-data bump pointers or MMIO/alias (not candidate-relevant). None resolved to the three characterized pools (heap `0xdd2b00`, resource manager `0x039c4000`, lease `0x180f700`), which use different access code.

## Ranked review queue (per the mandate)

1. `0xc97028` (returns a pointer).
2. The 2,031 unresolved-global sites (need interprocedural global resolution).
3. Clusters whose pointer-like deltas dominate (`0x162d688`, `0x1605cbc`, …).
MMIO/alias clusters (`0xfff00e48`, `0x40d02780`) are deprioritized — not pools.

## Closure test (fails, honestly)

The inventory may be called CLOSED only if every pointer-returning cluster has a bounded non-overlapping pool proof or is explicitly UNKNOWN. **It is not closed**: the 27 POSSIBLE_ALLOCATOR clusters have no statically bounded pool (checked arithmetic refuses to assume `base+size` without a known size), so their candidate reachability is **UNKNOWN**; and 2,031 sites have unresolvable globals. So:

**Allocator inventory: NOT CLOSED. Triaged — 75 counter/index clusters excluded, 27 possible-allocator clusters remain UNKNOWN for candidate reachability (none bounded, none matching the 3 known pools), and 2,031 sites have unresolvable backing globals.**

## Negative controls (all pass; `--self-test`, checked arithmetic)

Overlapping pool → reaches; pool above → no reach; pool-end overflow → UNKNOWN (not wrapped); dynamically-supplied base (None) → UNKNOWN. The overflow and dynamic-base controls are the required "overflowed pool end" and "dynamically supplied pool base" cases.

## Conclusion

No **known** pool reaches the candidate; the inventory is **not closed**; the residual is 27 possible-allocator clusters (UNKNOWN reachability) plus 2,031 unresolved-global sites. Carried to the candidate review as UNKNOWN.
