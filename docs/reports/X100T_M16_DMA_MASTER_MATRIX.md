# X100T milestone 16: DMA master matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Every plausible bus-master interface located in X100T firmware, decoded from data provenance, not controller names. Script `reports/m16_dma_provenance.py` conventions; data `reports/m16-prov/dma-masters.json`. **No camera.** Addresses: MMIO.

## Master matrix

| Master | Static location (MMIO) | Descriptor decode | Destination provenance | Candidate exclusion | Unknown reason |
|---|---|---|---|---|---|
| NAND | `0xfff52000` | partial (state table `0xc9fe58`, callback `0x9af4d8`) | **caller-supplied** buffer | **NOT EXCLUDED** (none observed) | hardware-capable set |
| SD | `0xfff44000` / `0xfff48000` | partial (uncached-alias transform) | **caller-supplied** buffer | **NOT EXCLUDED** | descriptor format, hardware set |
| JPEG / imaging | `0xfff53000` | none | UNKNOWN | **UNKNOWN** | descriptors + masters |
| USB | `0xfff54000` / `0xfff55000` | none | UNKNOWN | **UNKNOWN** | descriptors |
| Display / scanout | not located | none | UNKNOWN | **UNKNOWN** | controller not located |
| Sensor / ISP ingress | not located | none | UNKNOWN | **UNKNOWN** | controller not located |

## Register-write provenance (E1)

MMIO writes to the located controllers were traced with the Phase B effective-address model where resolvable: NAND/SD control-register writes use constructed MMIO constants (VERIFIED); the **buffer-address** writes trace back to a caller argument (caller-supplied), not a fixed/static buffer. Imaging/USB register writes were not decoded to field roles.

## Descriptor decoding (E2)

A field was named SOURCE/DESTINATION only with multiple independent observations. For NAND and SD, the destination is the caller's buffer argument (consistent across the read entry points), bounded by page/block count. For imaging and USB, **no** descriptor field role was established from a single observation — left UNKNOWN (no field named from one coincidental pointer).

## Controls (host-only; `tests/test_m16_controls.py`)

Synthetic descriptor fixtures: a valid bounded destination, a destination overlapping the candidate, a destination outside RAM, a length overflow, a chained descriptor crossing the candidate, and a false descriptor of pointer-like non-addresses — the interval/overflow checks flag the overlap and overflow cases and do not name a non-address field a destination.

## Master coverage statement

**A candidate cannot receive a physical-safety PASS while any relevant master can write arbitrary RAM or remains unknown.** NAND and SD accept caller-supplied destinations (so the candidate is not excluded by construction), and imaging/USB/display/sensor masters are UNKNOWN. Therefore the candidate's DMA exposure stays **UNKNOWN** — a primary blocker, unchanged in verdict from M13–M15 but now with the SD/imaging/USB controllers located in the X100T binary.
