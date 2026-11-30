# X100T milestone 16: effective-address analysis

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Soundness-oriented decomposition of every memory-access base against the candidate `0x4d0000`–`0x640000`. Script `reports/m16_effective_address_dataflow.py` (+ `--self-test`); data `reports/m16-prov/effective-addresses.jsonl`, `reports/m16-prov/address-coverage.json`. Hash-checked image (fails closed). **X100T BINARY VERIFIED for the model; not physical. No camera.**

## Goal: decompose the unknowns, not inflate the resolved count

M15 reported ~31% of bases resolved and ~69% unresolved, undifferentiated. M16's mandate is to say **why** each unresolved base is unresolved. The analyzer carries a per-register **provenance tag** alongside the value lattice; at each memory access an unresolved base is categorized by that tag.

## Model (stated for soundness)

Per region, word-by-word ARM decode (fixed 4-byte); forward value lattice (`Exact`/`Interval`/`Top`) with function reset at `push`/`stmdb sp!,{…lr}`; each register also carries a provenance tag. Resolved = base is `Exact`/`Interval` (non-indexed), or register-**indexed** with a base interval **and** a nearby `cmp`/`and` index bound. Everything else is **UNRESOLVED**, tagged by how the base was last produced. Unknowns are preserved, never forced to a range. **Not** modeled: cross-function argument/return value sets, full SSA joins, two-level pointer chains beyond one load — these land in the unresolved categories below (honest false-negative surface).

## Result (X100T BINARY VERIFIED, for this model)

| Measure | Count | % |
|---|---|---|
| Total memory accesses | 286,968 | (reproduces M15's 286,968) |
| Resolved (concrete / bounded-indexed) | 68,065 | 23.72 |
| Unresolved | 218,903 | 76.28 |
| **Candidate hits (resolved or bounded-indexed)** | **0** | — |

M16's resolved count (68,065) is **lower** than M15's (89,492) on purpose: M16 is stricter — a base produced by register arithmetic is now honestly categorized as unresolved rather than carried as an optimistic interval. Zero resolved or bounded-indexed access reaches the candidate.

## Unresolved bases, by reason (the decomposition)

| Reason | Count | % of unresolved | Meaning |
|---|---|---|---|
| register-arithmetic | 105,173 | 48.0 | base = `add`/`sub`/`orr`/`and`/shift of register(s); operands not resolved intra-function |
| register-indexed | 33,849 | 15.5 | `[base, index{,shift}]` without a resolvable base or index bound |
| arg (function argument) | 30,417 | 13.9 | base is r0–r3 at function entry — a caller-supplied pointer |
| loaded-pointer-from-memory | 19,241 | 8.8 | base loaded from a global/struct (`ldr rb,[rn,#imm]`) |
| other | 18,540 | 8.5 | base produced by an unclassified writer |
| call-result | 6,047 | 2.8 | base is the r0 return of a `bl`/`blx` |
| stack | 1,961 | 0.9 | base derived from sp/fp |
| call-clobbered | 1,959 | 0.9 | base is a caller-saved reg after a call |
| loaded-via-indexed | 1,611 | 0.7 | base loaded through an indexed load |
| entry | 105 | 0.05 | base live at region entry, no def seen |

## Is further offline work practical, per dominant category?

| Category | Practical offline? |
|---|---|
| register-arithmetic (48%) | **Partly** — many are struct `base+field` where base is a loaded pointer; full interval/SSA tracking of operands plus loop/mask bounds would resolve some, but a large fraction reduces to "pointer loaded from memory" and stays UNKNOWN. High effort, partial gain. |
| register-indexed (15.5%) | **Partly** — tighter loop-induction and array-stride analysis would bound more index ranges; unbounded indices stay UNKNOWN. |
| arg (13.9%) | **Needs interprocedural** argument value-set propagation to a fixpoint (summaries). Practical but large; the residual (caller passes an unknown pointer) stays UNKNOWN. |
| loaded-pointer-from-memory (8.8%) | **Mostly not** — requires whole-program alias/points-to, which is explicitly out of scope; stays UNKNOWN. |

## Candidate conclusion for this phase

**0 of 68,065 resolved/bounded accesses reach the candidate.** The 218,903 unresolved bases are now partitioned by reason, with the dominant classes (register-arithmetic, register-indexed, argument, loaded-pointer) each identified. No candidate overlap was silently discarded (the analyzer emits a record for every access, with its category). This is a stronger, more honest negative than M15 — and the unknown surface remains explicit and large. Not SAFE.
