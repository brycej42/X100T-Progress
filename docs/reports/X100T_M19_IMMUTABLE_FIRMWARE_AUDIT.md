# X100T milestone 19: immutable-firmware eligibility audit

*X100T research and development by Bryce Joles.*

2026-11-12. Re-audit of the M18 immutable-image optimization against the 11 required conditions (Section K). **HOST STATIC ANALYSIS. No camera.**

## The optimization

A load `ldr rb,[rt,#imm]` with `rt` an EXACT address in a resident (code/rodata) region reads the actual image word as the pointed-to pointer. This produced M18's +929 NO_OVERLAP.

## Condition-by-condition

| # | Condition | Status |
|---|---|---|
| 1 | CPU address → image offset mapping proven | **VERIFIED** (stock_image load map, hash-checked) |
| 2 | ARM access width valid | VERIFIED (4-byte word reads only) |
| 3 | Alignment honored | VERIFIED (word-aligned reads) |
| 4 | Endianness proven | VERIFIED (little-endian image reads) |
| 5 | Containing object read-only under the model | VERIFIED for the resident **code/rodata** units (the loaded image, not .bss/.data RAM) |
| 6 | No relocation changes the word before use | **INFERRED** — no runtime relocation into resident units observed; not exhaustively proven |
| 7 | No loader copies it into a mutable object read instead | **N/A to correctness of the direct read** — the optimization resolves the value at *that* address; if code reads a mutable copy elsewhere, that other load has a different (mutable) base and is handled separately |
| 8 | No overlay maps writable storage over the address | **INFERRED** — the overlay arena (`0x1980000`+) is above the resident units; no overlap observed |
| 9 | Not MMIO | VERIFIED (resident regions are below `0xfff00000`) |
| 10 | DMA/external writers cannot mutate the object | **UNKNOWN** — no modeled writer touches the resident regions, but physical DMA ownership is UNKNOWN (consistent with the project-wide DMA blocker) |
| 11 | Any alias maps to the same object only if proven | VERIFIED (only EXACT base addresses are resolved; no alias assumed) |

## Disposition

Conditions 6, 8, 10 are **INFERRED/UNKNOWN**, not proven. Condition 10 (DMA) is the genuine open risk. M19 **keeps** the optimization but labels its results **INFERRED-immutable** rather than VERIFIED, and records the DMA/relocation/overlay caveat in every witness. The optimization is **not** downgraded wholesale, because no evidence contradicts it and the resident code/rodata is the installed image; but its NO_OVERLAP results carry the "INFERRED-immutable, DMA-unproven" assumption, not a physical guarantee. This is the honest middle: sound under a documented closed-world assumption, flagged where that assumption is unproven.
