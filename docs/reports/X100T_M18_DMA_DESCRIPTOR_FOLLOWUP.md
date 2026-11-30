# X100T milestone 18: DMA descriptor follow-up

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-12. Secondary to CPU provenance. Data `reports/m18-prov/dma_findings.json`. **No camera.**

## Controllers (re-validated in the X100T binary)

NAND `0xfff52000`; SD `0xfff44000`/`0xfff48000`; imaging `0xfff53000`; USB `0xfff54000`/`0xfff55000`.

## Address-concept separation (kept distinct)

CPU source pointer · CPU transformed pointer (`A | 0x40000000`) · descriptor field · bus-visible address · physical destination. These are **not** collapsed into one address type.

| Master | Destination | Candidate risk |
|---|---|---|
| NAND | caller-supplied buffer | NOT EXCLUDED |
| SD | caller-supplied, `\|0x40000000` software-aliased | NOT EXCLUDED |
| imaging | descriptor not decoded | UNKNOWN |
| USB | descriptor not decoded | UNKNOWN |

## SD bit-30

The `| 0x40000000` is an **ALIAS_TRANSFORMED_POINTER** (software transform VERIFIED; MPU attribute split VERIFIED). `A` and `A|0x40000000` are **not** assumed to identify the same physical RAM — a SoC decode property, **UNKNOWN/BLOCKED**. The transform is not simplified away.

## Rule

A DMA destination that is caller-supplied preserves that fact; candidate DMA risk is **not** cleared merely because no current CPU-derived caller was observed to use it. Unknown DMA masters remain UNKNOWN. No new descriptor decode this milestone (CPU provenance was the priority).
