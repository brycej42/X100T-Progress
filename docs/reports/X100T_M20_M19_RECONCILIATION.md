# X100T milestone 20: M19 reconciliation (Gate E)

*X100T research and development by Bryce Joles.*

2026-11-12. Record-level reconciliation of the M19 census by an INDEPENDENT per-word differential. **No camera.** Data: `reports/m20-prov/population_reconciliation.json`, `m19_vs_m20_summary.json`.

## Per-word differential (whole executable corpus, 3,474,915 words)

Both verdicts computed per word: M19 = Capstone decode + mnemonic in the 8 MEM forms + MEM-operand base != PC; M20 = independent encoding-level oracle, non-PC-literal base.

| Category | Count |
|---|---|
| BOTH_MEMORY_AGREE | 288,356 |
| WIDTH_DISAGREEMENT | 0 |
| M19_ONLY | 0 |
| M20_ONLY | 357,570 |
| BOTH_NON_MEMORY | 2,623,634 |
| ONE_UNDECODED | 203,232 |
| BOTH_UNDECODED | 2,123 |
| **Total (accounting complete)** | **3,474,915** |

## Findings

1. **M19's 288,356 is reproduced EXACTLY** (`m19_recompute_vs_reported = 0`). The independent word-level replication of the M19 rule yields precisely 288,356 — the M19 census is mechanically confirmed, not merely trusted.
2. **Where both call a word a candidate-relevant memory access, widths agree 100%** (WIDTH_DISAGREEMENT = 0).
3. **M20 is a strict superset** (M19_ONLY = 0): M20 never misses a candidate access M19 counts.
4. **M20 finds 357,570 additional candidate-relevant memory instructions M19's census never enumerated.** This is a census-completeness gap larger than M19's post-indexed repair (1,388).

## Decomposition of the +357,570 (M20_ONLY top forms)

Block transfers M19 omits entirely: POP 59,737 · PUSH 27,406 · STM 20,871 · LDM 19,410 (= 127,424). Coprocessor/VFP: STC 29,554 · LDC 14,055 · VLDR 3,852. Dual: LDRD 13,684 · STRD 13,618. Signed: LDRSB 8,020 · LDRSH 7,922. Register-offset: STRB_reg 7,550 · STR_reg 6,755 · LDR_reg 3,715. The remainder (STR_imm 47,041, LDRB_imm 16,195, STRB_imm 15,410, LDR_imm 14,146, STRH 11,851, …) are words Capstone failed to decode (M19 silently dropped them) but the oracle decodes as memory instructions — data-as-code decoder disagreement.

## Revised baseline (as the milestone permits)

The M19 denominator 288,356 is relabeled **"M19 canonical enumerated population under M19 census rules."** The M20 independent candidate population is **645,926**. Neither is called the "true population." Both are reported with full provenance.

## Caveat (stated, not hidden)
Neither census separates code from data; the executable corpus is largely data (padding/tables) decoded as code by both tools. The categories measure decoder coverage and disagreement, not a proven instruction stream.


## Record-level population conservation (M20 finalization gate)

The four reported populations are reconciled by ONE record-level set partition with conservation equations (`reports/m20-prov/population_reconciliation.json`, schema v2; regression `test_population_reconciliation_conserves`). This replaces the earlier prose explanation of the 645,926 vs 605,099 gap.

```
oracle_candidate_relevant = reachable + dropped       : 645,926 = 605,099 + 40,827   ✓
reachable (Gate G)        = M19_MEM8 + non_MEM8        : 605,099 = 288,356 + 316,743  ✓
M20_only                  = non_MEM8 + dropped         : 357,570 = 316,743 + 40,827   ✓
oracle_candidate          = M19 + M20_only             : 645,926 = 288,356 + 357,570  ✓
```

- **288,356** — M19 canonical population: oracle candidate-relevant words that Capstone decodes to an MEM8 mnemonic (= BOTH_MEMORY_AGREE).
- **316,743** — Capstone-decodable but non-MEM8 (block/coproc/dual/signed/reg-offset new classes + data-as-code); analyzed by Gate G, never counted by M19. **This is exactly the auditor's `605,099 − 288,356 = 316,743`.**
- **40,827** — Capstone-UNdecodable candidate words; the Capstone-driven function-walk never reaches them, so Gate G does NOT analyze them. Carried **UNKNOWN/unanalyzed**, never NO_OVERLAP. The sole reason effaddr (605,099) < oracle census (645,926). OFFLINE-REMAINING for M21 (enumerate with the oracle end-to-end).
- **357,570** = 316,743 + 40,827 = M20_ONLY.

Every subtraction has a machine-readable reason; the partition satisfies conservation, not prose.
