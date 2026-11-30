# X100T milestone 24: candidate-range constant data-flow proof (Gate 2)

*X100T research and development by Bryce Joles.*

2026-11-12. Beyond alignment — a data-flow proof for the 94 candidate-range constants. **No camera.** Data: `reports/m24-prov/candidate_literals_dataflow.json`.

## (a) Literal load-site trace
0 of the 94 candidate-range literal occurrences are targeted by ANY PC-relative load (ldr/ldrb/ldrh/ldrd scanning a 4 KB window before each). None is fetched from the literal pool as a value.

## (b) Piecemeal reconstruction
Byte/halfword load + shift reconstruction is possible in principle; NONE is observed targeting these addresses.

## (c) Construction scan (the stronger path)
**4 movw/movt sites construct a candidate-range value** in [0x4d0000,0x640000). Each was traced to its use:

| Site | Value | Use | Pointer? |
|---|---|---|---|
| 0x91fe34 | 0x57619e | `cmp r2,r3` — comparison constant / range threshold | No |
| 0x10ac030 | 0x55ffff | `cmp r0,r3` — switch/range check constant | No |
| 0x10bb480 | 0x5c3a41 | `str r3,[fp,#-0x10]` — stored as stack DATA; r3 reloaded with 0x1530b28 before the next ldrb, so the candidate value is never dereferenced | No |
| 0x1184d8c | 0x609b07 | `ands r3,r3,r2,lsl r0` — bitwise mask operand | No |

**None of the 4 constructed values is used as a memory base / dereferenced** — all are comparison constants, stored data, or mask operands. This is consistent with and explains the census 0-DEFINITE-OVERLAP result.

## Verdict
No candidate pointer is formed from the 94 constants or from movw/movt construction. Per directive, this does not rely on alignment alone: the construction path was traced, and any base the census cannot resolve stays UNKNOWN (not cleared on alignment). This closes the literal-pointer question OFFLINE.
