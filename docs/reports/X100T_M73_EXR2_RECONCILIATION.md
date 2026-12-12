# X100T M73 — EXR II research reconciliation and cross-body matching

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track E. No Deep Research, no network, no LFS pointer materialized. the private upstream repository and the approved fork were read only; nothing was copied into the mod.

## Sources used in M73

| Source (read only) | Used for | Applicability to the X100T |
|---|---|---|
| the private upstream repository `recipes/README.md` (private source) | the documented recipe operations; "Opening RECIPES selects the loaded recipe" | behavior only; implemented independently (X100T_M73_RECIPE_IMPROVEMENTS.md) |
| the private upstream repository `noise-reduction/README.md` (private source) | the four named NR modes and their still-engine stage words | the X100T programs every word, and its ISO 3200 behavior matches the X70 note (X100T_M73_NOISE_REDUCTION.md); semantics per field not verified on this body |
| approved fork catalog `catalog/bodies/x100t/controls.json` and the experimental runner's `ROT` step | command-dial device input | direct: the X100T's own catalog (X100T_M73_COMMAND_DIAL.md) |
| X70 1.10 ELF and Ghidra corpus (`tools/arm_corpus.py`, read only) | the matches below | structural and semantic evidence |
| M72's grid search | the X100T and X70 tone grids are byte-identical | unchanged |

Other bodies (X-E2, X-E2S, X30, X-T1, X-T10, X100S) were not needed: the X100T catalog already declared the dial, and no new question needed their firmware. X100S has a catalog entry in the fork; it was not analyzed.

## Matcher: tone-key selection (`reports/m73_tools/match_keys.py`)

The M71 matcher (`reports/m71_tools/match.py`, unchanged: the first 12 ARM words with immediates and offsets masked) run on the routines decoded in M73. Output `reports/m73-prov/exr2/match_keys.json`. Every target hit itself exactly once, and every negative control (X70 resources, 64 MiB of seeded random words, register-permuted signatures) gave 0 hits.

| X100T routine | Role | X70 1.10 hit |
|---|---|---|
| 0x947ad0 | adjustment-data byte lookup | none |
| 0x109bf8c | key from code and DR variant | 0x109c814 (`FUN_0109c814`) |
| 0x109c0fc | code from mode, HL and SH | 0x109e874 |
| 0x109c594 | key dispatcher | 0x109ed0c |
| 0x109bfe0 | two-code key blend | 0x109e758 |
| 0x9e0988 | state row getter | 0x9dda30 |
| 0x9e0cac | DR variant getter | 0x9ddd54 |
| 0x93b4cc | grid lookup (M71 reference) | none at N = 12 |

**Verified semantic match: one.** X70's `FUN_0109c814` (Ghidra corpus) calls `FUN_009dd6dc(code, 0x3c, …)`, then `read_cfgdata_byte(*(u16 *)(0x1448854 + ((code − 1) × 6 + variant) × 2))`. That is the X100T's 0x109bf8c: the same ×6 variant stride into a u16 id table, resolved through the adjustment-data reader that X70 names `read_cfgdata_byte` (the X100T's 0x947ad0). Instruction, constant (×6), data reference (u16 table) and callee evidence agree.

**Probable structural matches: five** (0x109c0fc, 0x109c594, 0x109bfe0, 0x9e0988, 0x9e0cac). They are unnamed in the X70 corpus, and their callers and tables were not compared. They are recorded as probable only.

No hook was installed from any match.

## Coverage per M73 question

| Question | Result |
|---|---|
| Tone-table consumers | above; X70 shares the key structure |
| NR configuration | X70 stage map applies by word and ISO condition |
| Command-dial input | X100T catalog; no cross-body need |
| Native Q controls | X100T stock Q, exercised directly |
| Multi-frame | no cross-body source used; X100T run only |
| Native warnings (missing card film) | not reached; blocker kept |
| Keyboard resources | not revisited; native recipe naming stays blocked |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
