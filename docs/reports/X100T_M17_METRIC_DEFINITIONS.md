# X100T milestone 17: metric definitions

*X100T research and development by Bryce Joles.*

2026-11-11. What M17 counts, to end the "one memory-access number" ambiguity. **No camera.**

## Canonical candidate interval

Half-open **[0x004D0000, 0x00640000)** — start inclusive `0x4d0000`, end exclusive `0x640000`, size `0x170000` = 1,507,328 bytes. Encoded in machine data as `start_inclusive`/`end_exclusive` (`reports/m17-prov/effective_access_summary.json`), never as a prose hyphen range. A one-byte access at `0x640000` is **outside**; a 4-byte access at `0x4cfffe` or `0x63ffff` **overlaps** (full byte-footprint tested, `reports/m17_tools/interval_domain.py`).

## Counted populations (kept separate)

| # | Metric | M17 note |
|---|---|---|
| 1 | Unique decoded instruction addresses | 3,228,868 (92.9% of 3,474,915 code words; rest is data) |
| 2 | Memory-access instruction sites | the `ldr/str/…` sites analyzed |
| 3 | Access **records** classified | 288,656 (this analyzer's CFG replay; **not** directly comparable to M16's 286,968 — different decode/CFG model) |
| 4 | CFG-reachable | per-function from the entry block |
| 5 | Resolved (EXACT/bounded NO_OVERLAP) | 79,648 |
| 6 | Candidate-overlap (definite) | **0** |
| 7 | Candidate-may-overlap | **1** (over-wide loop-pointer interval) |
| 8 | Unresolved (UNKNOWN) | 181,290 + 27,717 (capped large functions) |

## Scope rule

One instruction can produce **one** access record here (the memory operand). "Zero candidate hit" means **zero definite OVERLAP among all classified records, plus one MAY_OVERLAP that could not be ruled out by imprecision** — it never means "the firmware never accesses the candidate" (the 209,007 UNKNOWN records may).
