# X100T milestone 34: the 0x8A0000 section table and the flash ledger (Gate 5)

*X100T research and development by Bryce Joles.*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.**

## The table is static firmware data

| Evidence | Record |
|---|---|
| The pointer word 0x8A0000 arrives in a **device (NAND DMA) write** of one 0x20000-byte block at boot. No CPU computes it | `reports/m34-prov/directory/directory.json` |
| After boot it reads `0x408A0040`, and the 8 entries plus the −1 terminator at 0x8A0040 are **byte-identical** to the decoded firmware unit `section_table` (loaded at 0x8A0000) | `test_ram_copy_equals_the_firmware_unit` |
| A watched boot over [0x8A0000, 0x8B0000) shows no write to the entries [0x8A0040, 0x8A016C) after that load. One CPU store (PC 0x1FA0) hits 0x8A0188 and one device load hits 0x8A0400 (section 4's code); both lie past the entries | `directory-table/directory.json` |

| Entry | id | Destination | Length | Blocks | Span | Use |
|---|---|---|---|---|---|---|
| 0 | 0 | 0x40000 | 0x20000 | 1 | [0x40000, 0x60000) | |
| 1 | 1 | 0xD0000 | 0x20000 | 1 | [0xD0000, 0xF0000) | |
| **2** | **2** | **0x130000** | 0x3A0000 | 29 | **[0x130000, 0x4D0000)** | **F16**, `0x920974(2)` |
| **3** | **3** | **0x640000** | 0xA0000 | 5 | **[0x640000, 0x6E0000)** | **F19**, `0x920974(3)` |
| 4 | 4 | 0x8A0400 | 0x1C0000 | 14 | [0x8A0400, 0xA60400) | |
| 5 | 5 | 0xF52B00 | 0x340000 | 26 | [0xF52B00, 0x1292B00) | |
| 6 | 6 | 0xF52B00 | 0x5C0000 | 46 | [0xF52B00, 0x1512B00) | |
| 7 | 7 | 0 | 0 | 0 | — | |

**No entry overlaps the candidate.** The candidate [0x4D0000, 0x600000) is exactly the gap between entry 2's end and the language bank.

## Ledger v3 (`reports/m34_tools/flash_ledger_m34.py`, `reports/m34-prov/flash_ledger_m34.json`)

F16 and F19 move from UNKNOWN to **BOUNDED_STATIC_TABLE** only because every check holds in code:

- the lookup's id is a constant (strict evaluation: F16 → 2, F19 → 3);
- the 15 loader instructions between the lookup and the reader call are exactly `dest = [e+4]`, `blocks = ([e+0x18] + 0x1FFFF) >> 17`, `flash = [e+0x14] >> 17`, with no other call;
- the entry is read from the firmware unit.

**Assumptions (stated, not proven):**

- A: RAM holds the unit's bytes when the loaders run (observed in two watched boots).
- B: F16 and F19 run only at boot (reader trace).
- C: ascending whole-block fill.

| Category | Sites |
|---|---|
| OVERLAP_RETAINED | **0** |
| UNKNOWN | **10** (was 12) |
| BOUNDED_STATIC_TABLE | 2 (F16, F19) |
| EXACT / BOUNDED_OUTSIDE | 6 / 1 |
| Table banks, disabled table, wrapper | 3 / 1 / 1 |

**Mutation controls** (`tests/test_m34_gates.py`): entry 2 one byte longer → OVERLAP (it would write 0x4D0000–0x4EFFFF); entry 3 moved down → OVERLAP; an aliased destination is reduced correctly; a missing id → UNKNOWN; a changed loader instruction → UNKNOWN.

**Correction.** The M31 ledger said both F16 and F19 use `0x920974(3)`. F16 uses **2**.

## Still UNKNOWN

- the other 10 flash sites;
- the 15 register writes (no device documentation; brute-force "value changing" in the emulator would make the program drive the model, which the emulator rules forbid);
- the 44 values plus 1 UNSAFE_ESCAPE;
- 1,028 held ABI sites.

The candidate's lower edge is still the end of a real boot load **with zero margin**, now known to come from a fixed table entry. **No safe region.**
