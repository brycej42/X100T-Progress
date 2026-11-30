# X100T milestone 37: indirect stores and the firmware section table (Gate 2)

*X100T research and development by Bryce Joles. Strict checker: M27 `witness_independent.py` (this project), inspected before use.*

2026-11-20. **Static analysis only. The section table is NOT shown to be immutable.**

## What is protected, and why

The static firmware unit `section_table` is loaded to RAM at 0x8A0000 (0x400 bytes). The flash loaders read:

- **header word 0** (`0x408A0040`, the entry table), through the getter `0x920958`, both directly and via the lookup `0x920974`;
- **header word 1** (`0x408A01A4`), via `0x9209dc`, for F05's destination;
- **header word 2** (0), via `0x9209c8`, which gates F05;
- **entries** [0x8A0040, 0x8A016C): F16 uses entry 2, F19 entry 3, and F05 entry 6;
- **the word at 0x8A01A8**, F05's destination (static `0x1980000`).

The scan therefore protects the whole unit, with the pointer word 0x8A0000 reported separately, and also checks the `0x40000000` alias.

## The checker, as inspected

`witness_independent.check` proves a footprint only from a straight-line window that ends at the site. The window stops before any entry-set address, starts with all registers unknown, tracks constants only, and treats a call as making everything unknown.

It **cannot bound a store through a loaded or computed pointer**. Its window **collapses to zero length** wherever most addresses are in the entry set. In `boot`, at address 0, small data words look like code addresses, so 434 of 835 boot store sites have no window at all.

## Three methods, reported separately (`reports/m37_tools/section_table_stores.py`)

| Method | What it can show |
|---|---|
| 1. Strict footprint | a constant-address store in or out of the unit |
| 2. Table-pointer provenance in the strict window | the base holds the getter's or lookup's result, a word loaded through the pointer, or a constant inside the unit |
| 3. Relaxed lookback (≤ 16 instructions, ignores entry-set boundaries, stops at unconditional transfers) | **a syntactic possibility only** (control may join inside); added after method 2 missed a real store |

## Results (606,147 store-shaped sites in the executable units; some are data words that decode as stores)

| Class | Sites |
|---|---|
| KNOWN_IN_TABLE (method 1) | **0** |
| KNOWN_POINTER_WORD (method 1) | **0** |
| KNOWN_OUTSIDE (method 1) | 40,431 |
| STACK_RELATIVE | 75,319 |
| TABLE_DERIVED (method 2) | **0** |
| UNKNOWN_BASE (methods 1–2) | **490,397 (80.9 %)** |
| POSSIBLE_TABLE_ALIAS (method 3, over the UNKNOWN_BASE sites) | **1**: boot `0x1fa0` |

**Boot `0x1fa0`.** The store is `str r3, [r2, #4]`, with r2 = `[0x8A000C]`. Statically, header word 3 is `0x408A0184`, so the store hits **0x8A0188**. That is the one CPU write the M34 watch recorded (PC 0x1FA0). It is inside the unit but in the structure header word 3 points to, which **none of the flash loaders reads**. It is a demonstrated, reachable store, but not into the data F05/F16/F19 depend on.

**Window collapse (zero-length strict windows / store sites):**

| Unit | Collapsed / sites |
|---|---|
| boot | 434 / 835 |
| kernel0 | 285 / 1,433 |
| kernel1 | 266 / 1,428 |
| section4 | 16,349 / 71,020 |
| section5 | 27,717 / 162,859 |
| overlay48 | 3,991 / 275,887 |
| overlay4a | 532 / 3,346 |
| overlay4b | 12,643 / 89,339 |

## Controls (`tests/test_m37_gates.py`)

**Positive:**

- a constant store into an entry → KNOWN_IN_TABLE;
- through the `0x408A…` alias → KNOWN_IN_TABLE;
- into the pointer word → KNOWN_POINTER_WORD;
- through a lookup result → TABLE_DERIVED;
- through `ldr` from the getter's result → TABLE_DERIVED;
- boot `0x1fa0` → POSSIBLE_TABLE_ALIAS (method 3).

**Negative:**

- a constant outside → KNOWN_OUTSIDE;
- an `sp` store → STACK_RELATIVE;
- a store through an unrelated load → UNKNOWN_BASE.

**Defects found by the controls and fixed before the run:**

- `ldr r0, [r0]` cleared the base's mark before reading it, so a load through the getter's result lost its provenance;
- method 2's blindness where windows collapse, handled by adding method 3.

## Conclusion

- **No store reaches the protected data through any constant address or any locally visible table-pointer derivation.** The only flagged store hits a structure the loaders don't read.
- **490,397 stores have bases neither method can bound**, so the section table is **not** proven immutable.
- Assumption A of F05/F16/F19 remains an assumption. It is now supported by:
  - the M34 boot watch (no write to the entries or to 0x8A01A8);
  - the M36 constant-reference scan;
  - this provenance scan.

  These are three methods, but none bounds computed-pointer stores in general.
