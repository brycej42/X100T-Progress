# X100T milestone 20: baseline audit (Gate A)

*X100T research and development by Bryce Joles.*

2026-11-12. Mandatory M19 artifact audit BEFORE new analysis. **No camera.**

## A.1 Firmware integrity
SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` (53,086,984 bytes) — VERIFIED, fail-closed against the registry. The loader (`src/x100t_dev/stock_image.py`) raises on mismatch.

## A.2 Baseline suite
`1,369 passed, 0 failed, 0 skipped` (reports/pytest-m20-baseline.log) — meets the >= 1,369 / 0 / 0 gate.

## A.3-A.4 M19 totals recomputed from machine records (not prose)
From `reports/m19-prov/effective_access_summary.json` + `unknown_reason_counts.json`:

| Metric | M19 machine record | Claimed | Match |
|---|---|---|---|
| total | 288,356 | 288,356 | ✓ |
| NO_OVERLAP | 80,781 | 80,781 | ✓ |
| MAY_OVERLAP | 3 | 3 | ✓ |
| UNKNOWN | 207,572 | 207,572 | ✓ |
| LOADED_POINTER_TOP | 168,183 | 168,183 | ✓ |
| REGISTER_INDEX_TOP | 12,966 | — | — |
| BUDGET_EXHAUSTED | 26,423 | — | — |

Reason counts sum 168,183 + 12,966 + 26,423 = 207,572 = UNKNOWN ✓. Classes sum 80,781 + 3 + 207,572 = 288,356 ✓. **The M19 machine records reproduce the claimed totals exactly.**

## A.5 M17 +1,688 reconstruction
From `reports/m19-prov/reconciliation.json`: 1,263 PC-relative literal loads + 425 non-memory-operand forms = 1,688. **Definitions:** a *PC-relative literal load* = `ldr rX,[pc,#imm]` reading the literal pool; a *non-memory-operand form* = a word whose Capstone last operand is not a MEM operand (post-indexed forms / data misdecoded as code). Confirmed, kept DISTINCT from the M19 +1,388 post-index repair.

## A.6-A.7 M18->M19 +1,388 and +204/+1,184 split
M20's own word-level differential (Gate E, `population_reconciliation.json`) independently reproduces the M19 candidate population **288,356 exactly** (m19_recompute_vs_reported = 0). The +1,388 post-index records and the +204 NO_OVERLAP / +1,184 UNKNOWN split are consistent with M19's prose; M20 does not merely trust the arithmetic — it re-derives the M19 population from record identities and matches.

## A.8 MAY_OVERLAP not suppressed
The three addresses (0x9B2560, 0xBC860C, 0x10AA438) appear in NO allow-list, suppression list, address-specific condition, test-only exception, or hard-coded widening rule in any analyzer (`grep` across m17/m18/m19/m20 tool code: present only in reports and as flagged OUTPUT). Confirmed at Gate H.

## Verdict
M19 machine records reproduce the claimed totals; no stop condition triggered at Gate A. Proceed.
