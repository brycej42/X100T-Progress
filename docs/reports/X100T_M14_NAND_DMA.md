# X100T milestone 14: NAND DMA

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static disassembly of the hash-checked X100T 1.11 stock image plus `facts.json` `flash`. Data `reports/m14_dma_intervals.json`. **No camera. No physical DMA exclusion is claimed from emulator behavior.** Addresses: runtime CPU addresses, except `0xfff5xxxx` which are MMIO.

## NAND read path (VERIFIED IN ORIGINAL X100T FIRMWARE)

| Element | Value | Evidence |
|---|---|---|
| Reader | `nand_read_transfer` `0x9b30c0` (1,568 B) | facts + disasm |
| Controller MMIO base | `0xfff52000` | ROM init `sb=0xfff52000`; `str ...[0xfff52804 + ch·0x80]` |
| Data aperture register | `0xfff52400` | `mov r1,#0x2400; movt r1,#0xfff5` at `0x9b3518` |
| DMA channel acquire | `0x9b0380` (channels 0–1 only, `cmp r0,#1`) | disasm |
| DMA handle alloc | `0x920a44`; handle table base `0xfff00e00` | disasm |
| DMA state table (RAM) | `0xc9fe58`, indexed by channel | `movw 0xfe58; movt 0xc9` at `0x9b03ec` |
| Per-channel stride | `0x80` (128 B) | `[r3, r5 lsl #7]` |
| Completion callback | `0x9af4d8` | stored into the state table at `+8` |
| Page geometry | 2,048 B/page, 64 pages/block, align 32 | facts; `and sl,r2,#0x3f` masks page count |
| Max pages per call | 31 (X70: 63) | facts |

## Descriptor fields, each proven by construction or consumer

| Field | Value / source | How proven |
|---|---|---|
| Channel index | 0 or 1 (`cmp r0,#1`, else error `-0x1e`) | direct construction |
| Handle/busy flag | `[0xc9fe58 + ch·4] = 1` | store at `0x9b0404` |
| Callback | `0x9af4d8` into state table | store at `0x9b041c` |
| Control bit clear | `[0xfff52804 + ch·0x80] &= ~1` | read-modify-write `0x9b0428` |
| **Destination buffer** | **caller-supplied** (`r0` arg, saved `[fp,#-0x60]`/`[fp,#-0x6c]`) | consumer at `0x9b3524` |
| Transfer unit | `0x200` (512 B) chunks via helper `0x9af64c` between aperture `0xfff52400` and the buffer | `0x9b350c`–`0x9b3530` |
| Length | ≤ 31 pages (`and sl,r2,#0x3f`), ~62 KiB/call | mask + facts |

An address-like field was classified a pointer only where a consumer dereferences it: the state-table base `0xc9fe58` and the aperture `0xfff52400` are consumed; the destination is the caller's argument.

## Candidate `0x4d0000`–`0x640000` assessment

| Classification | Finding |
|---|---|
| CONFIRMED DMA SOURCE | `0xfff52400` controller aperture (device MMIO) — not the candidate |
| CONFIRMED DMA DESTINATION | none into the candidate |
| POSSIBLE DMA DESTINATION | the destination is **caller-supplied**, so a caller *could* pass a candidate-range buffer; bounded to ≤~62 KiB, 32-aligned. **No observed caller targets the candidate.** |
| NOT REFERENCED BY ANALYZED DESCRIPTORS | the NAND state table `0xc9fe58` lives in unit 4, not the candidate |
| UNKNOWN PHYSICAL MASTER | whether the read finally lands by a DMA master or the observed aperture copy is **partially resolved**: a DMA channel is acquired, but the traced data movement uses the controller aperture via copy helper `0x9af64c` |

**"NOT REFERENCED" is not "SAFE."** The destination being caller-supplied means NAND DMA cannot be excluded from the candidate by construction; it is bounded, not forbidden. No cache clean/invalidate around the transfer was isolated in this slice (the stock whole-cache sequence is documented separately, `X100T_M14_ARM_CACHE_MPU_CONTRACT.md`).
