# X100T milestone 19: proof witnesses

*X100T research and development by Bryce Joles.*

2026-11-12. Independent validation of M19 NO_OVERLAP witnesses. Checker `reports/m18_tools/witness_checker.py` (reused); witnesses `reports/m19-prov/proof_witnesses.jsonl`. **No camera.**

| Check | Result |
|---|---|
| Sampled NO_OVERLAP witnesses | 500 |
| Accepted by independent checker | **500 / 500** |
| Rejected | 0 |

The checker independently parses the abstract value, re-computes candidate overlap over the full byte footprint, verifies width-vs-mnemonic, and re-reads the instruction bytes at the PC — it does **not** re-run the analyzer's fixpoint. All 3 MAY_OVERLAP records are retained and reviewed (`X100T_M19_NEGATIVE_CONTROLS.md`, `X100T_MILESTONE19_FINAL_REPORT.md`). Each NO_OVERLAP witness carries the INFERRED-immutable assumption where an immutable-firmware read contributed (`X100T_M19_IMMUTABLE_FIRMWARE_AUDIT.md`).
