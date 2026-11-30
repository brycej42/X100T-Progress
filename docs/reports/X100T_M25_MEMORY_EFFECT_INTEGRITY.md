# X100T milestone 25: memory-effect census integrity (Gate 4)

*X100T research and development by Bryce Joles.*

2026-11-16. Records: `reports/m25-prov/census_annotation.json`, `scope_extension_census.json`, `upstream_unit_crosscheck.json`. **NO SAFE REGION VERIFIED. No camera.**

## 1. The M24 census is preserved unchanged

| Population | Count |
|---|---|
| Candidate-relevant instruction sites (M24) | **645,926** (reproduced exactly) |
| Memory effects | **4,966,142** |
| Conservation: NO_OVERLAP + MAY + UNKNOWN + DEFINITE | 88,544 + 3 + 4,877,595 + 0 = 4,966,142 ✓ |
| The three MAY_OVERLAP (0x9B2560, 0xBC860C, 0x10AA438) | still flagged, no allowlist |

**Invariants.** Each effect ID is the site ID (sha256 of firmware hash, ISA, address and word, truncated to 16 hex digits) plus a child index, so every effect maps to exactly one parent site. Site IDs are unique because addresses are unique. Effect IDs are stable because the census is deterministic: M25 regenerated M22's outputs byte for byte. Synthetic havoc sites (the 40,827 Capstone-undecodable words) are retained. No UNKNOWN or MAY was promoted.

## 2. Annotation of that census (no counts changed)

| Partition | Sites |
|---|---|
| In upstream-executable units (kernel0/1, section4, section5) | 557,897 |
| In upstream **data** units (`resources2` 61,867, `resources3` 26,162) | **88,029 (13.6%)** |
| Oracle coprocessor over-count (UNDEFINED 17,120 + register-only 4,010) | **21,130** |

These are conservative over-counts: they add spurious sites and never hide real ones. An oracle v2 plus one controlled recount is scheduled for M26.

## 3. Our decompressor is independently confirmed

All 11 upstream fujimod X100T unit SHA-256s match our decoded bytes, including the two method4-compressed sections (`upstream_unit_crosscheck.json`).

## 4. Scope gap found and closed: boot and overlays

Upstream marks `boot` (0x0–0x20000) and overlays `48`/`4a`/`4b` (0x1980000–0x1F3A1E0) executable. The M19–M24 census never analysed them: `stock_image` does not load `boot`, and the overlay arena was outside the census roles. M25 censuses them as a **separate, separately named population** with the same machinery (hash-verified bytes; `scope_extension_census.py`):

| Unit | Sites | Effects | NO_OVERLAP sites | MAY_OVERLAP |
|---|---|---|---|---|
| boot | 1,461 | 2,287 | 265 | 0 |
| overlay48 | 311,461 | 369,555 | 6,823 | 0 |
| overlay4a | 7,263 | 12,150 | 651 | 0 |
| overlay4b | 239,755 | 1,258,006 | 19,846 | **1** |
| **Total** | **559,940** | **1,643,998** | **27,585** | **1** |

- **0 DEFINITE_OVERLAP.** Effect totals: UNKNOWN 1,613,927, NO_OVERLAP 28,070, MAY_OVERLAP 1.
- **New MAY_OVERLAP at overlay4b 0x1D0E158** (`ldrsheq r7,[r2,r8]`, base interval [0x2, 0x1927FF4]). Evidence says this is a literal-pool word, not an instruction: it sits right after `pop {…, pc}`, it is the target of `ldr sl,[pc,#0x128]` at 0x1D0E028, and its value is 0x01927BF8. The census reaches it only through its conservative fall-through edge after a return. **Kept as MAY_OVERLAP**, not suppressed. A generic CFG fix goes to M26 with fixtures: no fall-through after an unconditional `pop {…pc}` / `ldm …{pc}`, and PC-load targets treated as data. That fix would move such a site to UNKNOWN, never to NO_OVERLAP.

Across both populations: **0 DEFINITE_OVERLAP, 4 MAY_OVERLAP.**

## 5. Edge-case coverage

`tests/test_m25_analysis.py`, with M20–M24 controls carried forward, covers:

- block transfers and VFP double stride;
- pre- and post-index addressing and writeback;
- PC-relative and PC-based block footprints;
- conditional instructions on the taken branch;
- register-offset addressing;
- width-sensitive boundaries at 0x4CFFFE, 0x63FFFE and 0x640000;
- 32-bit wrap;
- unknown never being NO_OVERLAP;
- undecodable words as havoc;
- mutable-pointer TOP;
- candidate-range writes.

## Not claimed

Zero definite overlap is **not** evidence that the candidate RAM region is safe. 4,877,595 + 1,613,927 UNKNOWN effects and 4 MAY_OVERLAP sites remain, and DMA, interrupt and dynamic writers are outside the model.
