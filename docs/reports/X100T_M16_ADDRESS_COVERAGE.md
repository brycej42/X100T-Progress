# X100T milestone 16: address coverage

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Decode and resolution coverage for the effective-address analysis. Data `reports/m16-prov/address-coverage.json`. **X100T BINARY VERIFIED for the model. No camera.**

## B1 — instruction decode coverage

ARM state only (the firmware is "ARMv7 ARM state; Cortex-R4F", `firmware.json` — so a single ARM decode mode is justified by the binary's declared state, not guessed; no Thumb regions were assumed). Fixed 4-byte decode.

| Region | Role | Words | Decoded | Undecodable (data) |
|---|---|---|---|---|
| `0x40000` | kernel | 14,056 | 14,041 | 15 |
| `0xd0000` | kernel | 14,048 | 14,032 | 16 |
| `0x130000` | resident-module | 937,638 | 828,448 | 109,190 |
| `0x640000` | resident | 131,989 | 124,275 | 7,714 |
| `0x8a0400` | resident | 849,992 | 789,390 | 60,602 |
| `0xf52b00` | resident | 1,527,192 | 1,458,682 | 68,510 |
| **Total** | | **3,474,915** | **3,228,868 (92.9%)** | **246,047 (7.1%)** |

The 7.1% undecodable words are embedded data (literal pools, dispatch/resource tables, font/resource blobs — the resident-module at `0x130000` is mostly resource data, hence its lower 88% decode). A word-by-word sweep means a data word never desyncs the following code.

## Resolution coverage

| Category | Count | % of 286,968 |
|---|---|---|
| Resolved (concrete non-indexed) | ~67,900 | 23.7 |
| Indexed, bounded, outside candidate | ~165 | 0.06 |
| **Candidate hits** | **0** | 0 |
| Unresolved | 218,903 | 76.28 |

## Unresolved by reason (counts and %)

| Reason | Count | % of total | Further offline work |
|---|---|---|---|
| register-arithmetic | 105,173 | 36.6 | partial (operand interval/loop bounds) |
| register-indexed | 33,849 | 11.8 | partial (loop-induction/stride) |
| function-argument | 30,417 | 10.6 | interprocedural summaries (large) |
| loaded-pointer-from-memory | 19,241 | 6.7 | needs points-to (out of scope) |
| other | 18,540 | 6.5 | mixed |
| call-result | 6,047 | 2.1 | interprocedural return value-sets |
| stack | 1,961 | 0.7 | stack-frame reconstruction |
| call-clobbered | 1,959 | 0.7 | ABI/call-site |
| loaded-via-indexed | 1,611 | 0.6 | points-to |
| entry | 105 | 0.04 | region-entry roots |

## Previous vs new

| Metric | M15 | M16 |
|---|---|---|
| Total accesses | 286,968 | 286,968 (reproduced) |
| Resolved | 89,492 | 68,065 (stricter model) |
| Unresolved | 197,476 | 218,903 |
| Unresolved **categorized**? | No | **Yes** (10 reasons) |
| Candidate hits | 0 | 0 |

M16 resolves fewer but **categorizes all** unresolved — the milestone's stated priority (soundness and visible unknowns over a large resolved count). The resolved delta is because M16 does not carry register-arithmetic bases as optimistic intervals.

## Coverage gate (met)

Unresolved sites are partitioned by reason; the four largest categories (register-arithmetic, register-indexed, argument, loaded-pointer = 89% of the unresolved) each received an explicit practicality note; negative controls pass (`X100T_M16_FALSE_NEGATIVE_BOUNDARIES.md`); no candidate overlap was discarded (one JSONL record per access); unknowns remain visible. A zero candidate hit is reported **with** this coverage, not as a standalone PASS.
