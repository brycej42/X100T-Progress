# X100T milestone 17: DMA descriptor and bus-address provenance

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Revalidated from the X100T binary (controller constants re-resolved). Data `reports/m17-prov/dma_address_provenance.json` (via `reports/m16_dma_provenance.py`). **No camera.** MMIO addresses.

## Controllers (re-validated in the X100T binary)

| Master | MMIO | Constructed refs |
|---|---|---|
| NAND | `0xfff52000` | 13 |
| SD | `0xfff44000`, `0xfff48000` | 29 |
| imaging | `0xfff53000` | 27 |
| USB | `0xfff54000`, `0xfff55000` | 14 |

These are confirmed as movw/movt MMIO constants in the X100T binary, not taken from this prompt or the X70.

## Address-domain separation (kept distinct)

**CPU pointer → transformed CPU alias → descriptor field → bus-visible address → physical RAM** are five distinct concepts and are not collapsed:

| Concept | Status |
|---|---|
| CPU buffer pointer (NAND/SD destination) | caller-supplied (VERIFIED IN FIRMWARE) |
| Transformed CPU alias `A \| 0x40000000` | software arithmetic (VERIFIED BY STATIC ANALYZER); MPU region-1 non-cacheable attribute (VERIFIED IN FIRMWARE) |
| Descriptor field meaning | partially decoded (NAND/SD); imaging/USB UNKNOWN |
| Bus-visible address | UNKNOWN (no SoC data) |
| Physical alias identity (`A` ≡ `A\|0x40000000` same RAM) | **UNKNOWN / BLOCKED** (SoC decode, not in firmware) |

Wording used: "software-generated address alias intended to access a differently attributed MPU region; physical identity is unverified." Never "physical uncached alias" as a fact.

## Candidate exposure

NAND and SD accept caller-supplied destinations (candidate **not excluded**); imaging/USB/display/sensor are UNKNOWN. No master is marked safe for the absence of a decoded descriptor. Unchanged verdict: DMA candidate exposure **UNKNOWN**.
