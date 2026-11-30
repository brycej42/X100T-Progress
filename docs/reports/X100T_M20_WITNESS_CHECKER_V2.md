# X100T milestone 20: witness checker v2 (Gate I)

*X100T research and development by Bryce Joles.*

2026-11-12. A more independent NO_OVERLAP validator. **No camera.** Code: `reports/m20_tools/witness_checker_v2.py`. Data: `reports/m20-prov/witness_results.jsonl`.

## What v2 reconstructs (not trusts)

For each NO_OVERLAP witness, v2 rebuilds from first principles: reads the instruction bytes at the PC from the verified firmware image; decodes the memory effect with the ENCODING-LEVEL oracle (independent of the producing analyzer); confirms the serialized form/footprint match the independent decode; re-parses the serialized abstract value and RE-COMPUTES candidate overlap over the full footprint. It accepts only if the independent decode is a candidate-relevant memory effect AND the recomputed class is NO_OVERLAP. It does not trust the serialized effective address, interval endpoints, width, or mnemonic.

## Results

| Witness set | Accepted | Rejected |
|---|---|---|
| M20 (`witness_results.jsonl`) | 2,000 / 2,000 | 0 |
| M19 (`proof_witnesses.jsonl`, re-checked) | 500 / 500 | 0 |

## Corruption battery (each REJECTED — host controls `test_m20_controls.py`)

address mutated into candidate · bound widened to span candidate · footprint corrupted (no longer matches independent decode) · PC repointed to a non-memory word · unparseable value · boundary corruption (value at candidate end−1). All rejected. The block-footprint control confirms an LDM of 8 registers just below the candidate is NOT NO_OVERLAP.

## Sampling

The full-run witness emitter caps at 2,000 NO_OVERLAP witnesses (stratified across functions encountered in the CFG walk). This is a sample of the 86,070 NO_OVERLAP population, not the whole; the exact sample and cap are recorded. Checking every witness is feasible in principle (the checker is O(1) per witness) and is left as an OFFLINE-REMAINING scale-up; the 2,000-sample + corruption battery is the M20 evidence.
