# X100T milestone 18: allocator closure

*FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-12. Semantic clusters, not raw site counts (per the M17 reconciliation that raw counts are heuristic noise). Data `reports/m18-prov/allocator_clusters.json`. **HOST STATIC ANALYSIS. No camera.**

## Basis

Raw allocator-like site count is **not** used as progress (M17 showed a one-instruction window change moves 123 sites). The semantic cluster triage (M16) stands: ~102 clusters by mutated global; 75 counter/index clusters; 27 possible-allocator clusters; a large UNRESOLVED_GLOBAL_BUCKET.

## Known pools (candidate reachability, checked 32-bit arithmetic)

| Family | Backing | Reaches candidate `[0x4d0000,0x640000)`? |
|---|---|---|
| dlmalloc heap | `0xdd2b00`–`0xf52b00` | No (base above candidate) |
| image-resource manager | `0x039c4000`+ | No |
| resource lease (group `0x22`) | `0x180f700` | No |

Only `ALLOCATOR_PROVED`/`RESOURCE_POOL_PROVED` families may contribute allocator-return range information; the three known families do, and none reaches the candidate. The 27 possible-allocator clusters are **not** proved allocators (no bound), so they yield no return range and stay UNKNOWN for candidate reachability.

## M18 contribution

M18's effective-address analysis does **not** rely on allocator return ranges (no cluster is `ALLOCATOR_PROVED` beyond the three known, which miss the candidate). An allocator return is only used after proving pool base/end/growth/alignment/overflow — not inferred from global mutation, size rounding, or a pointer-looking return. Inventory remains **NOT CLOSED**; closing it needs the interprocedural global resolution (OFFLINE-REMAINING).
