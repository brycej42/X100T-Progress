# X100T milestone 24: ORACLE_ONLY audit (Gate 1)

*X100T research and development by Bryce Joles.*

2026-11-12. Proving the 6,417 ORACLE_ONLY words are data vs code. **No camera.** Data: `reports/m24-prov/oracle_only_audit.json`.

ORACLE_ONLY = words the encoding oracle decodes as a candidate-relevant memory op but Capstone decodes to a DIFFERENT (non-memory) mnemonic. Both decode the same bytes; disagreement ⇒ ambiguous/data-as-code.

| Signal | Result |
|---|---|
| Total ORACLE_ONLY | 6,417 |
| **Non-AL condition code** (data-as-code indicator) | **5,904 / 6,417 = 92.0%** |
| Oracle forms | STC 1,980 · LDM 1,515 · LDC 1,456 · STM 843 · VSTM 304 · VLDM 274 · SWP/STREX … |
| Capstone decode of same bytes | mcrr/mrrc/mrrc2/vmov (register transfers, non-memory) |
| DEFINITE_OVERLAP among them | **0** |

Real ARM code is overwhelmingly AL/unconditional; a near-uniform spread across all 16 condition codes (top 0x4 = 2,948) is characteristic of DATA. The oracle conservatively reads these coprocessor/block-space bytes as memory (so they are counted, never dropped); Capstone reads the same bytes as register transfers. None is a proven candidate access (0 definite). The 38 PC-base VFP VLDM/VSTM from the M23 first pass are already excluded as PC-based. Conservative treatment: counted, UNKNOWN unless a sound base proves NO_OVERLAP.
