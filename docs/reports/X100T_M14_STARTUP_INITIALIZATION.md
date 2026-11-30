# X100T milestone 14: startup initialization map

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static analysis of the hash-checked X100T 1.11 stock image (`src/x100t_dev/stock_image.py`, which fails closed on a firmware-hash mismatch). Script `reports/m14_initialization_map.py` (+ `--self-test` negative controls); data `reports/m14-init/initialization_map.json`. **No camera. Addresses are runtime CPU addresses unless noted.**

## Method and scope

Every loaded code region (kernels `0x40000`/`0xd0000`, section 4 `0x8a0400`, section 5 `0xf52b00`, resident `0x640000`, resident-module `0x130000`) was disassembled word-by-word (ARM is fixed 4-byte, so a data word never desyncs the rest). Two things were extracted: **store loops** (a store/STM inside a short backward branch — a clear or copy loop) and **constructed 32-bit addresses** (movw/movt pairs). SCOPE: static main firmware only. This cannot see the loader at RAM 0 (not in the load map's units) or any ROM stage.

## Store/clear/copy loops (VERIFIED IN ORIGINAL X100T FIRMWARE)

1,341 store loops found: 777 `store-loop`, 523 `store-writeback`, 41 `stm-block`. By region: section 5 `0xf52b00` 765, section 4 `0x8a0400` 526, kernels 50. These are the firmware's own block-init / block-copy sites. The milestone's terminology is kept: these are **startup/runtime clear and copy ranges**, not labelled `.bss` unless the package structure says so.

## Large zero ranges (from Jake's `mod_target` facts, emulator-derived)

| Range | Bytes | Class | Grade |
|---|---|---|---|
| `0xbde520`–`0xf52b00` | 3,622,368 | startup zero region | UPSTREAM SOURCE FACT (facts `mod_memory.bss_clears`), emulator-derived |
| `0x152e2e0`–`0x1977800` | 4,495,648 | startup zero region | same |

These are the two large firmware clear ranges. **Neither overlaps either candidate** (both start at `0xbde520` or above, the candidates end at `0x640000`/`0x840000`). Checked by `overlaps()` in the script.

## Candidate-region overlap (the Phase B adversarial result)

| Candidate | Firmware zero-range overlap | Constructed addresses landing inside | Verdict |
|---|---|---|---|
| `0x4d0000`–`0x640000` | **None** | 3 constants, numerically inside | No initialization overlap in analyzed main-firmware paths |
| `0x7c0000`–`0x840000` | **None** | 7 constants, numerically inside | Already rejected (fonts); no new init overlap |

### The 3 + 7 constants are not pointers (VERIFIED IN ORIGINAL X100T FIRMWARE)

Every movw/movt value that falls numerically in a candidate was disassembled in context; none is used as a memory base:

| pc | value | Use | Why not a pointer |
|---|---|---|---|
| `0x91fe34` | `0x57619e` | `cmp r2,r3; bls` | comparison bound |
| `0x95dbb8` | `0x5fdfb2` | `add r2,r6,r2` | offset added to a base |
| `0x10bb480` | `0x5c3a41` | `str r3,[fp,#-0x10]` | stored local value |
| `0xbb3a0c`×5 | `0x7f0491` | `str r3,[r5,#0xc]` | data written to a struct field |
| `0x12b8160`×2 | `0x7fffff` | `str r0,[r3,#0x6ec]` | 23-bit **mask** written to a register field |

This matches the milestone-12 resolution of the "seven address-like registers": numeric coincidence with a range is not a pointer into it. **The absence of a CPU write into the candidate is not a physical safety certificate** — it is one more negative observation, not a positive ownership proof.

## Negative controls (all caught; `--self-test`)

| Control | Expected | Result |
|---|---|---|
| Interval that should overlap | detected | caught |
| Interval shifted to the boundary | not detected | caught |
| Correct copy length (no overlap) | no overlap | caught |
| **Oversized copy length** expands destination into candidate | overlap detected | caught |
| movw/movt pair into the candidate | resolved to `0x4d0000` | caught |
| Wrong-endian header word | ≠ true value | caught |

A firmware-hash mismatch aborts the analysis (`stock_image.load` raises before parsing).

## What this does and does not establish

- **Establishes**: no analyzed main-firmware initialization loop clears or copies into `0x4d0000`–`0x640000`, and no constructed address is a pointer into it. VERIFIED IN ORIGINAL X100T FIRMWARE, SCOPE static main firmware.
- **Does not establish**: anything about the loader at RAM 0, the boot ROM, DMA masters, or runtime-derived (register-computed, not movw/movt) addresses. Those remain UNKNOWN. The candidate stays **UNKNOWN PHYSICAL SAFETY**.
