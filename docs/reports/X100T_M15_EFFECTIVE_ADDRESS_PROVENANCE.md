# X100T milestone 15: effective-address provenance

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Adversarial static dataflow against the candidate `0x4d0000`–`0x640000`. Script `reports/m15_effaddr_provenance.py` (+ `--self-test`); data `reports/m15-prov/effaddr_provenance.json`. Loads the hash-checked stock image (fails closed on mismatch). **No camera. SCOPE: static main firmware + modeled emulator paths. Not SAFE.**

## Why this goes beyond milestone 14

M14 searched clear/copy loops and constants *numerically inside* the candidate (10 found, all non-pointers). An address can reach the candidate with **no literal candidate value** — via a PC-relative `adr`, a literal-pool `ldr rX,[pc,#off]`, an `add`/`sub` chain, a register copy, or a pointer passed as a call argument. This analyzer resolves those.

## Static model and its coverage (stated, as required)

A per-function value lattice tracks each register as `C(const)`, `I(interval)` or `TOP(unknown)`, through: `movw`/`movt`, `mov imm`, `mov reg,reg`, `add`/`sub` with immediate, `adr`, **PC-relative literal-pool loads** (the literal word is read from the image), and register copies; a loaded pointer and any caller-saved register after `bl` become `TOP`; state resets at each `push` (function entry). Every memory access (`ldr`/`str`/`ldrb`/`…`/`ldrd`) and every call argument (`r0`–`r3` at `bl`/`blx`) whose resolved base/value can intersect the candidate is a **HIT**. A `TOP` base is **not** called "outside" — it is counted as the coverage boundary.

**Covered**: intra-function constant/interval address construction incl. literal pools and PC-relative; candidate pointers passed as call arguments. **Not covered** (→ `TOP`, counted, not excluded): register-indexed bases (`[rn, rm]`), pointers loaded from globals/structs, cross-function argument/return provenance, stack spill/reload. These are the explicit residual false-negative surface.

## Result (VERIFIED IN ORIGINAL X100T FIRMWARE, for the covered model)

| Measure | Count |
|---|---|
| Memory-access bases **resolved** to a concrete/interval value | 89,492 |
| …of those, **landing in the candidate** | **0** |
| Candidate pointer passed as a **call argument** | **0** |
| Memory accesses with an **unresolved (`TOP`) base** | 197,476 |

So, across ~287k analyzed memory accesses, **every one whose base the analysis could resolve lands outside the candidate**, and **none** passes a candidate pointer into a call. The 197,476 unresolved-base accesses are the honest boundary: the analysis cannot prove they miss the candidate, only that it could not resolve them.

## Negative controls (all pass; `--self-test`)

Synthetic ARM fixtures, each a candidate access the scanner must catch (or, for #15, must not):

| # | Pattern | Detected |
|---|---|---|
| 1 | `movw`+`movt` into candidate, then store | yes |
| 2 | base below candidate + offset crossing in | yes |
| 3 | base above candidate − offset | yes |
| 4 | base + `add` chain | yes |
| 8 | callee-returned pointer (base `TOP`) | counted as unknown, not missed-as-outside |
| 9 | **literal-pool** load of a candidate pointer, then store | yes |
| 14 | candidate base after an alignment op | yes |
| 15 | candidate value built but never used as an address | correctly **not** flagged |
| demo | pc-literal pointer the M14 literal/range scan would **miss** | **caught** (proves the new analysis adds coverage) |

The `demo` control is the required demonstration that the previous literal/range strategy would miss a pc-literal pointer while this analysis detects it.

## Dynamic evidence (modeled emulator paths)

The candidate was watched with byte sentinels across modeled states (boot, REC init, menu, film selection, JPEG/effects capture, playback, SD ops, power-off) in prior milestones (`X100T_MEMORY_SAFETY.md`, M11/M12): **no modeled device or CPU write touched it**. SCOPE: this is a **write** detector over executed paths only. It does not observe reads or execution, and unrepresented states (RAW, movie, Wi-Fi, service, updater, recovery) are **not** covered. "No dynamic hit" means **NO HIT IN EXECUTED EMULATOR PATHS**, never SAFE.

## Conclusion

Within the covered static model (incl. literal pools, PC-relative and call-argument passing) **no resolved effective CPU address reaches the candidate** (0 of 89,492 resolved). The residual surface is 197,476 unresolved-base accesses — register-indexed and pointer-loaded bases, and cross-function provenance — which stays **UNKNOWN**. The candidate is not downgraded to SAFE; this strengthens the negative but does not close the false-negative class.
