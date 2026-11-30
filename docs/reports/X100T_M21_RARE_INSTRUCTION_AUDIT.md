# X100T milestone 21: rare-instruction audit (Gate 6)

*X100T research and development by Bryce Joles.*

2026-11-12. Targeted coverage of low-frequency memory families. **No camera.**

Families verified by synthetic fixtures AND counted in the firmware census (`reports/m20-prov/m19_vs_m20_summary.json` M20_ONLY forms):

| Family | Synthetic fixture | Firmware occurrences (M20_ONLY, data-as-code-inclusive) |
|---|---|---|
| LDREX/STREX (exclusive) | yes | present (STREX conditional-store modeled) |
| SWP/SWPB (RMW) | yes | present |
| LDRD/STRD (dual) | yes | 13,684 / 13,618 |
| LDRSB/LDRSH (signed) | yes | 8,020 / 7,922 |
| LDC/STC (coprocessor) | yes | 29,554 / 14,055 |
| VLDR/VSTR/VLDM/VSTM | yes | 3,852 |
| LDM/STM/PUSH/POP (block) | yes | 127,424 |

No "rare instruction" exemption: every potentially memory-affecting form is classified or carried UNKNOWN; unknown opcodes become `<undec>` havoc markers, never dropped. The 40,827 Capstone-undecodable words are the largest rare/unknown class and are fully accounted (`undecodable_classification.json`).
