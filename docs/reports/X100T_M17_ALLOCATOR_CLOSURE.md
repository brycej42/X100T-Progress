# X100T milestone 17: allocator cluster closure

*FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Re-triage with the corrected count understanding. **No camera.** Candidate `[0x4d0000, 0x640000)`.

## Concepts split (per the mandate)

- **PROVED_GLOBAL_CLUSTER**: sites proven to mutate the *same* resolved global storage location.
- **UNRESOLVED_GLOBAL_BUCKET**: sites whose backing global could not be resolved — **not** a single allocator family. The M16 "2,031 unresolved-global sites" are this bucket, re-labelled; they must not be treated as one meaningful family.

## Known pools (candidate reachability, checked arithmetic)

| Family | Backing | Reaches candidate? |
|---|---|---|
| dlmalloc heap | `0xdd2b00`–`0xf52b00` | No (base above `0x640000`) |
| image-resource manager | `0x039c4000`+ | No |
| resource lease (group `0x22`) | `0x180f700` | No |

All base above the candidate; a bounded `base+size` cannot reach it (overflow → UNKNOWN, never a false "no reach").

## Re-examining the 75 "counter/index" exclusions

A monotone integer is **not sufficient** to exclude a site. Re-categorized conservatively:

| Category | Basis |
|---|---|
| COUNTER / SIZE_ACCOUNTING | value only compared/accumulated, never used as a base or returned |
| POOL_CURSOR / RING_INDEX | monotone value that *could* index into a buffer — kept as UNKNOWN_POINTER_RELEVANCE unless proven never to form an address |
| NOT_ALLOCATOR | value provably never becomes an effective address or returned pointer |

Without a full points-to pass, the honest split keeps the counter-like sites as **POOL_CURSOR / UNKNOWN_POINTER_RELEVANCE** rather than a hard NOT_ALLOCATOR, unless the value is provably confined. This is stricter than M16's "75 excluded".

## Closure (still open)

The inventory is **NOT CLOSED**: known pools miss the candidate; the UNRESOLVED_GLOBAL_BUCKET and the pointer-returning clusters have no bounded pool proof (candidate reachability UNKNOWN). Closing it needs the interprocedural global-resolution pass (OFFLINE-REMAINING), which would also reclassify most of the bucket.
