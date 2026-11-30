# X100T milestone 13: runtime memory map

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Consolidates `X100T_EXECUTABLE_MEMORY_FORENSICS.md`, `X100T_MEMORY_SAFETY.md`, `X100T_BOOT_RESEARCH.md` and the load map in `firmware/x100t/1.11/sd-boot.json`. Static firmware plus emulated stock; **no hardware. NO SAFE REGION VERIFIED.**

## Runtime regions (VERIFIED IN ORIGINAL X100T FIRMWARE unless noted)

| Region | Range | Role | DMA writes? | Grade |
|---|---|---|---|---|
| Loader + vectors | `0x0`–`0x40000` | Reset vectors, CP15/MPU setup | — | VERIFIED |
| Kernel 0 | `0x40000`+`0xdba0` | Kernel | — | VERIFIED |
| Kernel 1 | `0xd0000`+`0xdb80` | Kernel | — | VERIFIED |
| Resident unit 2 | `0x130000`–`0x4c3a98`, padded to `0x4d0000` | Resident module | — | VERIFIED (padding VERIFIED IN EMULATION) |
| **Candidate gap** | `0x4d0000`–`0x640000` | Unclaimed by the two known allocators; **mod region** | **UNKNOWN** | ownership UNKNOWN |
| Resident unit 3 | `0x640000`–`0x6c0e54` | Resident | — | VERIFIED |
| Language fonts | `0x6e0000`…; `0x7c0000`–`0x840000` in Traditional Chinese | Resident fonts | — | VERIFIED IN EMULATION |
| Resident unit 4 | `0x8a0400`–`0xbde520` | Resident (section 4) | — | VERIFIED |
| Heap | `0xdd2b00`–`0xf52b00` | dlmalloc-style | — | VERIFIED (allocator code) |
| BSS clears | `0xbde520`–`0xf52b00`, `0x1526160`–`0x19758c0` | zero-filled | — | UPSTREAM SOURCE FACT |
| Resident unit 5 | `0xf52b00`–`0x1526160` | Resident (section 5) | — | VERIFIED |
| Overlay arena | `0x1980000`–`0x1f40000` | Demand-loaded overlays | NAND load | VERIFIED; guarded by MPU regions 5–7 |
| Image-resource manager | from `0x039c4000` | Allocator; Halation lease group `0x22` | Likely (image engine) | VERIFIED (allocator), DMA UNKNOWN |
| Recording reservations | `0x039c4000`–`0x1ff4aa60` | Capture buffers | Likely | UPSTREAM SOURCE FACT |
| Uncached alias | `0x40000000`+ | Non-cacheable RAM alias (MPU region 1, `0x30c`) | Device buffers addressed here | VERIFIED (region); use VERIFIED IN EMULATION |
| Device registers | `0xfff00000`+ | MMIO (MPU region 3) | — | VERIFIED |
| Stacks | Not located for X100T | per-task | — | UNKNOWN |

## Overlay ownership across modes

The candidate gap `0x4d0000`–`0x640000` was watched with sentinels through boot, menu, a photo, playback, bracketing and power-off in 13 languages: **unchanged by any modeled device** (`X100T_MEMORY_SAFETY.md`). But coverage is per *modeled* mode. A region unused in normal shooting may still be touched during:

| Mode | Candidate gap exercised? | Note |
|---|---|---|
| Early boot / decompression | Partly (sentinels after install) | Pre-install ROM/loader use UNKNOWN |
| Normal shooting, playback, bracket | Yes, unchanged | VERIFIED IN EMULATION |
| JPEG/RAW capture engines | Only modeled stages | Unmodeled codec DMA UNKNOWN |
| SD / USB operations | SDHCI modeled; FF80 not run on hardware | UNKNOWN beyond models |
| Recovery / service mode | Not exercised | UNKNOWN |

## Data structures of interest

- Overlay guard arguments at `0xdcd8d0`; guard caller `0x9dc8ec`; MPU clear `0x9dc8fc` (regions 5–7).
- `cfgdata` pointer at `0xbe0008` (12,453,704), reader `0x947b50` (9,730,768).
- `mod_memory` facts: stock static mod regions at `0x4d0000` (size `0x130000`) and `0x7c0000` (size `0x80000`); BSS clears `0xbde520`–`0xf52b00` and `0x1526160`–`0x19758c0`.

## Candidate locations and their unresolved use

| Candidate | Stock use found | Emulator writes | DMA | MPU XN by stock | Verdict |
|---|---|---|---|---|---|
| `0x4d0000`–`0x600000` | None (gap after unit 2 padding) | None | UNKNOWN | No | ownership UNKNOWN; **mod's current 4-film region** |
| `0x7c0000`–`0x840000` | Traditional Chinese fonts | Written in zh-TW | — | No | **rejected** (font use) |
| around `0x5a0000` | inside the gap | None | UNKNOWN | No | emulator mod image placement; not an approved physical address |

All candidate rows remain **UNKNOWN** for physical ownership. No region is classified safe.
