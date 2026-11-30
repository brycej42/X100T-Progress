# X100T milestone 21: population reconciliation (Gate 1)

*X100T research and development by Bryce Joles.*

2026-11-12. The M20 populations, reconciled at record level, then CLOSED by the M21 end-to-end census. **No camera.** Data: `reports/m20-prov/population_reconciliation.json`, `reports/m21-prov/effect_census.json`.

## M20 conservation (carried in, verified)

```
645,926 (oracle candidate-relevant) = 605,099 analyzed + 40,827 Capstone-undecodable (unanalyzed in M20)
605,099 = 288,356 (M19 MEM8) + 316,743 (new-class + data-as-code)
357,570 (M20_ONLY) = 316,743 + 40,827
```

## M21 closes the 40,827 gap

M20's effective-address pass reached only 605,099 because it built its instruction stream from Capstone. The M21 effect census enumerates end-to-end with the independent oracle, keeping Capstone-undecodable words as synthetic havoc markers, so it classifies **all 645,926** sites:

```
M21 instruction-site population = 645,926   (== the full oracle candidate population; 40,827 blind spot CLOSED)
```

## Instruction-site vs memory-effect denominators (named)

| Denominator | Count |
|---|---|
| Instruction sites (one per memory instruction) | 645,926 |
| Memory effects (block transfers expanded one-to-many) | 4,966,142 |

The two are never compared without naming them. The effect count exceeds the site count because block transfers (and oracle-decoded data-as-code block forms) expand to one child per register.
