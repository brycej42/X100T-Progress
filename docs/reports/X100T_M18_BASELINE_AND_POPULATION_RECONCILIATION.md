# X100T milestone 18: baseline and population reconciliation

*X100T research and development by Bryce Joles.*

2026-11-12. The mandatory M17 audit, done **before** extending the analyzer. Data `reports/m18-prov/m17_audit_reconciliation.json`. **HOST STATIC ANALYSIS. No camera.**

## Baseline (Gates 1-3)

| Check | Result |
|---|---|
| Firmware SHA-256 | `8c84b29e…f3dd3d` — **verified** (fail-closed scanners) |
| M17 suite | **1,351 passed, 0 failed, 0 skipped** reproduced (`reports/pytest-m18-baseline.log`) |
| Film/effect/mod source | **identical** to `records/m17-end` (mod/* and film_assets hashes) |

## 1. Exact M17 percentages (numerator/denominator)

Against M17's **reported** total 288,656: NO_OVERLAP 79,648/288,656 = **27.593%**; MAY_OVERLAP 1/288,656 = **0.00035%**; UNKNOWN 209,007/288,656 = **72.407%**. (79,648 + 1 + 209,007 = 288,656 ✓.)

## 2. Metric discrepancy — M17 wording CORRECTED

M17's final report said "a lower resolved count than M16" (M17 79,648 vs M16 68,065). **That is wrong: 79,648 > 68,065.** The two numbers are **different metrics**, not comparable:

- **M16_RESOLVED_BASE** (68,065): memory-access bases resolved to a concrete/interval value, inside or outside the candidate.
- **M17_PROVEN_NO_OVERLAP** (79,648): accesses **proven not to overlap** the candidate under the sound domain — which also proves NO_OVERLAP for bounded-interval bases M16 left unresolved.

So M17_PROVEN_NO_OVERLAP legitimately exceeds M16_RESOLVED_BASE. **This supersedes the M17 "lower resolved count" phrasing** (the comparison was invalid; the metrics differ). The underlying intent — soundness over resolved count — stands, but the specific comparison was wrong and is corrected here, not in the historical M17 report.

## 3. Access-population delta — PROVEN cause (not guessed)

M17 total 288,656 − M16 total 286,968 = **+1,688**.

**Cause (verified):** the canonical count of non-PC-base memory-access instructions is **exactly 286,968** (matches M16). M17's capped-function path (functions > 1,500 instructions, 68 of them) classified `i.mnemonic in MEM` **without excluding a PC base**, so it counted 1,688 **PC-relative literal loads** (`ldr [pc,#imm]`, which read the literal pool, not RAM) as access records. Verified: the 68 capped functions hold 27,717 mem-mnemonic ops = 26,029 non-PC + **1,688 PC-relative**; 286,968 + 1,688 = 288,656.

**Classification: 1,688 ADDED records that are not RAM accesses.** They landed entirely in `UNKNOWN-fn-too-large`, so they did not affect NO_OVERLAP or the candidate result — but they inflated the UNKNOWN count.

## 4. Corrected M18 population basis

The canonical, consistent population is **286,968** non-PC-base memory accesses. Corrected percentages: NO_OVERLAP 79,648/286,968 = **27.755%**; UNKNOWN (209,007 − 1,688 = 207,319)/286,968 = **72.245%**; MAY_OVERLAP 1/286,968.

## 5. M16 category percentages — scope locked

The M16 reason figures (reg-arith 105,173; indexed 33,849; argument 30,417; loaded 19,241; 77.40% and 86.19%) are percentages of **M16's** unresolved (218,903). They are **not** reused as percentages of M17/M18 UNKNOWN. M18 recomputes its own UNKNOWN reason distribution against the M18 population (`X100T_M18_EFFECTIVE_ADDRESS_RESULTS.md`).

## Stable ACCESS_ID (for the M16→M17→M18 map)

`ACCESS_ID = sha256(firmware_sha256 | isa_state | function_entry | instruction_address | opcode_identity | micro_access_index | access_kind | access_width)`. One architectural instruction with several accesses (e.g. LDM) emits a stable `micro_access_index`. An access is never identified by instruction address alone.
