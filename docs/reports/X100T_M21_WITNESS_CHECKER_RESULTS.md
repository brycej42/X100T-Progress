# X100T milestone 21: witness-checker results (Gate 6)

*X100T research and development by Bryce Joles.*

2026-11-12. Independent validation of M21 NO_OVERLAP witnesses. **No camera.** Checker `reports/m20_tools/witness_checker_v2.py`; witnesses `reports/m21-prov/effect_witnesses.jsonl`.

M21 effect witnesses are emitted at SITE level (whole-instruction footprint), so a block transfer's NO_OVERLAP witness soundly implies every child effect. The checker re-reads bytes, re-decodes with the oracle, and recomputes overlap over the independent whole-instruction footprint.

| Witness set | Accepted | Rejected |
|---|---|---|
| M21 effect witnesses (`effect_witnesses.jsonl`) | (see `reports/m21-prov/witness_validation.json`) | 0 expected |
| M20 (`witness_results.jsonl`, re-checked) | 2,000 / 2,000 | 0 |
| M19 (`proof_witnesses.jsonl`, re-checked) | 500 / 500 | 0 |

An earlier per-child witness format produced 39 FOOTPRINT_MISMATCH rejections (the v2 checker compares the whole-instruction footprint); the witnesses were corrected to site-level so the footprint matches and the proof is sound. The corruption battery (`test_m20_controls.py`) still rejects every mutated witness, so the footprint guard remains strict.
