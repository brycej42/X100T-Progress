# X100T milestone 22: effect-to-site census audit

*X100T research and development by Bryce Joles.*

2026-11-12. Per-EFFECT records, conservation, and effect-level witnessing. **NO SAFE REGION VERIFIED. No camera.** Tools: `reports/m22_tools/effect_records.py`, `witness_checker_effect.py`. Data: `reports/m22-prov/effect_records_summary.json`, `effect_records_sample.jsonl`, `effect_witnesses.jsonl`, `witness_validation.json`. Candidate `[0x4d0000,0x640000)`.

## Result (full population)

| | Count |
|---|---|
| Instruction sites | **645,926** |
| Memory effects (one-to-many) | **4,966,142** |
| Effect DEFINITE_OVERLAP | **0** |
| Effect MAY_OVERLAP | **3** |
| Effect NO_OVERLAP | 88,544 |
| Effect UNKNOWN | 4,877,595 |
| **Conservation violations** | **0** (conservation_ok) |

Checked at the finer EFFECT granularity (4.97M effects, not just 645,926 sites): still **zero definite candidate overlap** and the same three MAY_OVERLAP.

## Per-effect records (Gate 2)

Each effect record carries: instruction address, site_id, effect type (read/write), base register (or `literal`), index register, offset, child offset, bit-width + byte-width, endianness (`little`), form, abstract value, and the resulting memory range `[start, end]` (concrete when the base resolves, else the abstract interval). Site_id = sha256(fw|A32|addr|word)[:16] ties every effect to its originating instruction. The full ~4.97M-row table is regenerable; a stratified sample (`effect_records_sample.jsonl`) is stored, with full aggregate counts and conservation covering ALL effects (the repo forbids bulk regenerable output).

## Conservation (Gate 2)

For every site, Σ(effect widths) == site footprint (block transfer = count×element-width; single = width). **0 violations across all 645,926 sites.** A stride bug (block children strided by 4 bytes even for 8-byte VFP-double coprocessor elements) was found by this check and fixed (stride = element width); conservation then held exactly. Regression: `test_conservation_single_and_block`, `test_block_child_offsets_stride_by_width`, `test_full_effect_census_zero_definite_conservation`.

## Effect-level witnessing (Gate 2)

`witness_checker_effect.py` reconstructs each NO_OVERLAP effect from firmware bytes, re-decodes with the oracle, locates the child effect at the recorded child offset, and recomputes overlap over that child's own footprint. **2,000 / 2,000 accepted, 0 rejected.** Corruption battery (mutate into candidate, widen to span, unparseable) each rejected. HAVOC/synthetic effects stay UNKNOWN (never safe without proof).

## Reconciliation with M21 (Gate 2)

Site/effect totals equal M21's (645,926 / 4,966,142). The record-level identity holds: 645,926 = 605,099 (Capstone-analyzed) + 40,827 (previously undecodable, now oracle-enumerated). NO_OVERLAP effect count differs slightly from M21's site-level figure because this is the EFFECT denominator (named), not the site denominator.

## The one MAY_OVERLAP example (Gate 2)

`ldrb [r1,#1]!` at 0x9B2560 remains MAY_OVERLAP: its loop-pointer interval includes the candidate; not suppressed. No new fine-grained DEFINITE overlap appeared, so no halt was triggered.
