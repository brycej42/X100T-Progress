# X100T milestone 28: tests and safety case (Gate 6)

*X100T research and development by Bryce Joles.*

2026-11-18.

## Regression

| Run | Result |
|---|---|
| Baseline | 1,655 passed, exit 0, 289.61 s |
| Final | **1,694 passed, 0 failed, 0 skipped, exit 0**, 280.87 s |

Tiers: replay 890, host 620, static 128, boots 56. There were no regressions, and no test was removed or skipped. New tests: 24 in `test_m28_gates.py` and 15 in `test_m28_hide_films.py`.

**Two test-side fixes during development** (the code under test was right):

- `ldr r1,[pc]` reads its own address + 8. The literal fixture was at the wrong index.
- The older `base1-c4` record has no `card_valid` field. The comparison uses `recipe_status`, which carries FILMS_LOADED, plus a direct `card_valid` check on the new run.

## Adversarial coverage added

**Metamorphic:**

- moving the candidate boundary under an access flips it to an overlap;
- shifting access and boundary together keeps the class.

**Mutated literals:** 0x100000 gives no overlap; 0x500000 and 0x63FFFE give overlap.

**Callee-save audit:** frame and leaf pass; an unsaved write, a mismatched pop, sp imbalance, a save-slot store, an indirect call, an svc, an unbounded switch, a nested failure and recursion all fail.

**Supervisor calls:** they clear registers in STRICT mode.

**Firmware-pinned facts:**

- the language-bank table rows;
- the `bl 0x94cd3c` loader call;
- the SD0 `mvn` construction;
- the dial descriptor and its unique transition table.

## Conservation

- The held-site rows equal the 1,028 pending addresses in order.
- The unresolved-value explorer events equal the M26 records for all 83.
- The census ledger is unchanged: main NO 84,147 / UNKNOWN 540,649; boot+overlays NO 26,925 / UNKNOWN 531,757; 0 MAY; 0 DEFINITE.

## Safety case

- **0 definite overlap and 0 possible overlap** in the instruction-level census. **This is not safety.** M28 found a stock writer — the NAND language bank — covering [0x600000, 0x640000) inside the stated candidate, invisible to the census.
- **The 1,028 held sites stay UNKNOWN.** Their AAPCS and callee-audit evidence is not promotion.
- **The 83 unresolved values stay UNKNOWN.**
- **DMA:** every master has run-time destinations and is UNKNOWN.
- **Interrupts, allocator, cache and aliasing:** UNKNOWN / PHYSICAL-BLOCKED.
- **No region is safe without hardware evidence, and none is claimed.**

NO SAFE REGION VERIFIED.
PHYSICAL TESTING NOT READY.
NO CAMERA EXECUTION.
GO/NO-GO: NO-GO.
