# X100T milestone 15: SD DMA

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Located from the X100T 1.11 firmware itself — **no X70 address imported**. Data `reports/m15-prov/dma_map.json`. **No camera.** Addresses: runtime CPU addresses; `0xfff4xxxx` are MMIO.

## X100T SD host controller (VERIFIED IN ORIGINAL X100T FIRMWARE)

| Element | Value | Evidence |
|---|---|---|
| SD host controller MMIO | `0xfff44000` (28 constructed refs) and `0xfff48000` | movw/movt scan of the resident code |
| Register init window | `0xfff48100`–`0xfff48500`, cleared in a loop (`str r1,[r3],#4; cmp r3,#0xfff48500; bne`) | disasm `0x9299a4`–`0x9299c0` |
| Block-read entry | `storage_read_blocks` `0x94cbcc` | sd-boot `storage_redirect` + disasm |
| DMA-block entry | `storage_dma_blocks` `0x94ca88` | same |
| Ready gate | global `0xb66c9c` (`cmp #1`) | disasm |

These are X100T addresses, confirmed in the 1.11 binary; the EXR-family `0xfff44000` SD base is now verified for the X100T, not inherited.

## Destination provenance (VERIFIED IN ORIGINAL X100T FIRMWARE)

In `storage_read_blocks`/`storage_dma_blocks`, the destination buffer is the **r0 argument** (saved to its stack frame at offset −`0x2c`), the block number is r1, and the count/flags word is r2. Crucially:

At `0x94cc24` the routine sets bit 30 (`0x40000000`) in the descriptor word it holds in r7. At `0x94cc28` it saves that word to its stack frame at offset −`0x24`.

The descriptor word gets bit 30 (`0x40000000`) set — the **non-cacheable alias** (MPU region 1, `X100T_M14_ARM_CACHE_MPU_CONTRACT.md`). So SD block DMA addresses its buffer through the uncached alias rather than relying on per-transfer cache maintenance of a cached buffer.

## Destination classification

| Class | Finding |
|---|---|
| FIXED | No |
| STATIC_BUFFER | No |
| ALLOCATOR_RETURN | UNKNOWN (caller may pass an allocator buffer) |
| **CALLER_SUPPLIED** | **Yes** (r0 argument) |
| DESCRIPTOR_DERIVED | No (buffer is the argument; the alias bit is OR-ed into the flags word) |
| DEVICE_APERTURE | controller at `0xfff44/48xxx` |
| UNKNOWN | hardware-capable destination interval |

## Observed vs permitted vs hardware-capable

| Category | Finding |
|---|---|
| OBSERVED_DESTINATIONS | Not enumerated in this milestone (UNKNOWN) |
| SOFTWARE-PERMITTED_DESTINATIONS | Any caller buffer; accessed through the uncached alias; bounded by block count | 
| HARDWARE-CAPABLE_DESTINATIONS | **UNKNOWN** — needs SoC/controller data not in the firmware |

## Candidate `0x4d0000`–`0x640000`

**POSSIBLE destination** — the buffer is caller-supplied, so a caller could pass a candidate-range buffer (uncached-aliased); **none observed**. Not excluded by construction, same as NAND (`X100T_M14_NAND_DMA.md`). Not SAFE.

## Negative controls

The interval/length/overflow controls are shared with the Phase B/D `--self-test` harnesses (`tests/test_m15_controls.py`): zero-length, maximum-length, unaligned, destination just below / ending at / beginning at the candidate start, length crossing the candidate, and 32-bit wraparound are all exercised against the `overlaps`/checked-arithmetic helpers. Malformed scatter/gather and unknown flag bits are **not** modeled (the firmware's scatter/gather structure was not traced) → UNKNOWN, not invented.
