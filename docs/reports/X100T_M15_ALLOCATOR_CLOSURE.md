# X100T milestone 15: allocator closure

*FujiMod and `lib/record-memory` by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Two-strategy allocator discovery. Script `reports/m15_allocator_closure.py` (+ `--self-test`); data `reports/m15-prov/allocator_closure.json`. Hash-checked image. **No camera. The inventory is NOT claimed complete.**

## Bottom-up discovery (VERIFIED IN ORIGINAL X100T FIRMWARE, for the signature)

A metadata-mutation signature — load a global pointer, advance it (`add`/`sub`), store it back — found **2,291 sites** across the resident code. This is a superset (any load-modify-store to a global matches, including counters and non-allocators), but it establishes the key adversarial fact: there are **thousands** of global-pointer-mutation sites, far more than the three fully characterized allocator families. The inventory cannot be called complete.

## Top-down: the three characterized families (from M14, carried)

| Family | Backing | Grows | Reaches candidate? | Grade |
|---|---|---|---|---|
| dlmalloc-style heap | `0xdd2b00`–`0xf52b00` | up | **No** | VERIFIED IN ORIGINAL X100T FIRMWARE |
| image-resource manager | `0x039c4000`–`0x1ff4aa60` | up | **No** | VERIFIED |
| resource lease (group `0x22`) | `0x180f700` | slot | **No** | VERIFIED IN EMULATION |

Each bases **above** `0x640000` and grows away; none reaches the candidate (`X100T_M14_ALLOCATOR_AND_POOL_CONTRACTS.md`, reachability controls pass).

## Closure test (fails)

The inventory may be called "closed for analyzed main firmware" only if all significant pointer-returning clusters are classified, no unresolved allocator-like mutator remains, wrapper chains terminate in identified owners, candidate reachability is evaluated per family, and UNKNOWN sources are listed. **The third and fourth conditions fail**: 2,291 mutation sites are unclassified, and the Phase B analysis leaves 197,476 memory accesses with an unresolved base — any of which could be an unknown allocator's return consumed as a pointer. So:

**Allocator inventory: NOT CLOSED. Three families characterized and none reaches the candidate; the UNKNOWN pointer-source surface is large (2,291 mutation sites; 197,476 unresolved-base accesses).**

## Negative controls (all pass; `--self-test`, checked arithmetic)

| Control | Expected | Result |
|---|---|---|
| Pool base below candidate but size reaches it | reaches | caught |
| Pool entirely below | no reach | caught |
| Pool above | no reach | caught |
| **Pool-end 32-bit overflow** | UNKNOWN (not wrapped to a small value) | caught — `pool_end` raises `OverflowError` → `None` |

The overflow control is the required "arithmetic overflow in pool-end computation" case: the checked arithmetic refuses to wrap, yielding UNKNOWN rather than a false "no reach".

## Conclusion

No **known** allocator reaches the candidate, but the allocator inventory is **not closed**, so this is a bounded negative, not an exclusion. The residual UNKNOWN pointer sources are carried into the candidate adversarial review (`X100T_M15_CANDIDATE_ADVERSARIAL_REVIEW.md`).
