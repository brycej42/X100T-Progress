# X100T milestone 19: M17/M18 reconciliation

*X100T research and development by Bryce Joles.*

2026-11-12. Record-level reconciliation (Gate 2). Data `reports/m19-prov/reconciliation.json`, `reports/m19-prov/m17_1688_reconciliation.json`. **HOST STATIC ANALYSIS. No camera.**

## The 1,688 M17→M18 delta, decomposed at record level

M18 attributed the whole 1,688 to PC-relative literal loads. Record-level enumeration **corrects** that:

| Component | Count | Nature |
|---|---|---|
| PC-relative literal loads (`ldr [pc,#imm]`) | **1,263** | architectural memory reads of the literal pool; **candidate-irrelevant** (not RAM accesses). Each enumerated with access_id, bytes, literal target in `reports/m19-prov/m17_1688_reconciliation.json` |
| Instructions whose `operands[-1]` is not a MEM operand | **425** | post-indexed forms / data misdecoded as code (e.g. `ldrb pc,[r1],#-0x351`); the M18 capped path counted them via `i.mnemonic in MEM` but they are not candidate-relevant via `operands[-1]` |
| **Total** | **1,688** | |

So M18's "1,688 = PC-relative literal loads" is **superseded**: it is 1,263 PC-relative + 425 non-`operands[-1]`-MEM forms. (The record-level listing is machine-checkable.)

## Why this matters

Tracking down the 425 revealed the **post-indexed soundness gap** (`X100T_M19_BASELINE_AND_POPULATION.md`): the analyzer missed 1,388 post-indexed memory accesses across the whole firmware. The reconciliation thus did more than account for a delta — it found an unsound omission, which M19 fixes.

## Normalized comparison discipline

M17 (288,656), M18 (286,968) and M19 (288,356) use **different populations**. M19 reports the M18→M19 funnel over the M19 population (288,356) and states the population change explicitly; it does **not** present a raw cross-population NO_OVERLAP delta as an improvement. The M18 80,577 NO_OVERLAP is over 286,968; the M19 count is over 288,356 (with +1,388 mostly-UNKNOWN post-indexed accesses added).
