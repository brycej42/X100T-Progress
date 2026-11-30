# X100T milestone 18: proof-witness validation

*X100T research and development by Bryce Joles.*

2026-11-12. Independent validation of NO_OVERLAP witnesses. Checker `reports/m18_tools/witness_checker.py`; witnesses `reports/m18-prov/proof_witnesses.jsonl`. **No camera.**

## Witness chain

Each NO_OVERLAP witness carries: ACCESS_ID, firmware hash, PC, function, mnemonic, width, abstract value, outcome, candidate interval. (A sampled 500 witnesses are emitted; the schema is `reports/m18-prov/schema.json`.)

## Independent checker (Gates 18-20)

The checker does **not** re-run the fixpoint. It independently: parses the abstract value into non-wrapping segments, re-computes candidate overlap over the full byte footprint with its own interval code, checks the width matches the mnemonic, and (with the image) re-reads the instruction bytes at the PC to confirm the mnemonic. It **rejects** malformed/incomplete witnesses and any whose independent recompute is not NO_OVERLAP.

## Results

| Check | Result |
|---|---|
| Sampled witnesses accepted | **500 / 500** |
| Rejected | 0 |
| Corrupt control (value mutated into the candidate) | **rejected** |
| Corrupt control (missing `width` field) | **rejected** |

The assertion and its oracle are separate: the main analyzer produces the witness; the independent checker validates it with its own overlap code. Controls in `tests/test_m18_controls.py` (`test_checker_accepts_valid_no_overlap`, `test_checker_rejects_*`).
