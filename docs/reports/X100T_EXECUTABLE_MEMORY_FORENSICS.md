# X100T executable memory forensics

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. Static analysis of the verified 1.11 update (SHA-256 `8C84B29E…F3DD3D`) and fresh emulated boots of **unmodified stock**. **NO SAFE REGION VERIFIED.** Nothing here was run on a camera. Earlier census, sentinel and reference work is in `X100T_MEMORY_SAFETY.md`; this extends it.

## Runtime memory model

| Area | Range | Source | Grade |
|---|---|---|---|
| Loader, vectors | `0x0`–`0x40000` | Load map | VERIFIED IN STOCK FIRMWARE |
| Kernels | `0x40000`+`0xdba0`, `0xd0000`+`0xdb80` | Load map | VERIFIED IN STOCK FIRMWARE |
| Resident module, unit 2 | `0x130000`–`0x4c3a98`, padded load to `0x4d0000` | Load map; sentinel saw the padding written | VERIFIED IN STOCK FIRMWARE, padding VERIFIED IN EMULATION |
| **Candidate gap** | `0x4d0000`–`0x640000` | Between units | Unclaimed by the two known allocators; ownership UNKNOWN |
| Resident unit 3 | `0x640000`–`0x6c0e54` | Load map | VERIFIED IN STOCK FIRMWARE |
| Language fonts | Observed from `0x6e0000`; `0x7c0000`–`0x840000` written in Traditional Chinese | Census | VERIFIED IN EMULATION |
| Resident unit 4 | `0x8a0400`–`0xbde520` | Load map | VERIFIED IN STOCK FIRMWARE |
| BSS clears | `0xbde520`–`0xf52b00`, `0x1526160`–`0x19758c0` | Jake's generated target | UPSTREAM SOURCE FACT, emulator-derived |
| Heap | `0xdd2b00` up to `0xf52b00` | Allocator code | VERIFIED IN STOCK FIRMWARE |
| Resident unit 5 | `0xf52b00`–`0x1526160` | Load map | VERIFIED IN STOCK FIRMWARE |
| Overlay arena | `0x1980000`–`0x1f40000` | Load map; guards | VERIFIED IN STOCK FIRMWARE |
| Image-resource manager | From `0x039c4000` | Allocator code | VERIFIED IN STOCK FIRMWARE |
| Recording reservations | `0x039c4000`–`0x1ff4aa60` | Jake's `research/mod-region.md` | UPSTREAM SOURCE FACT |
| Uncached alias | `0x40000000`+ | Loader MPU region 1 (`0x30c`, non-cacheable); developed plane addressed there | VERIFIED IN STOCK FIRMWARE (region), VERIFIED IN EMULATION (use) |
| Device registers | `0xfff00000`+ | Loader MPU region 3 | VERIFIED IN STOCK FIRMWARE |
| Stacks | Not located for X100T | | UNKNOWN |

Ranges that come only from the emulator's configuration: the DMA windows below, and the board's RAM size (512 MiB window).

## MPU, from stock code

`reports/cp15_census.py` decoded every CP15 access in the loaded units (`reports/memory-forensics/cp15.json`).

| Finding | Detail | Grade |
|---|---|---|
| MPU register writes in the application | 8, all in two routines: `0x8a0700` (RGNR, DRACR = 3, DRBAR, DRSR = size << 1 \| 1 \| subregions << 8) and `0x8a0724` (clears a region's size, access and base) | VERIFIED IN STOCK FIRMWARE |
| Their use | Guard windows over overlay ranges while sections load (regions 5–7 cleared by `0x9dc8fc`) | INFERRED, strong (`X100T_BOOT_RESEARCH.md`) |
| Access word 3 | AP = 0: no access, a fault on touch | VERIFIED IN STOCK FIRMWARE (encoding) |
| Loader region 0 | Base 0, 1 GiB, access `0x303`: full access, **XN clear**, write-back | VERIFIED IN STOCK FIRMWARE; whether ROM or later code changes it on hardware is UNKNOWN |
| SCTLR writes | Kernel `0x425f4`, `0x42620` (and `0xd25f4`, `0xd2620`); application `0x8a04b4` disables I (`0x1000`) or D (`0x4`), `0x8a04e0` enables them after ICIALLU and the Cortex-R4 DCIALL (`c15,c5,0`) | VERIFIED IN STOCK FIRMWARE |
| TCM region registers | No writes to ATCM/BTCM region registers in the application units | VERIFIED IN STOCK FIRMWARE (absence in scanned units; loader not scanned) |

So, as far as stock's own code shows, nothing marks `0x4d0000`–`0x640000` execute-never, and the only runtime MPU changes are the overlay guards. That is necessary for execution there, not sufficient: the ROM, the secondary core and hardware state are unmeasured.

## The seven address-like register values, resolved

`X100T_MEMORY_SAFETY.md` listed seven registers whose values fell inside a candidate range. `reports/mmio_writers.py w1` traced every write to their blocks with the writing PC (stock, boot to REC, menu, one shot; `reports/memory-forensics/w1/writers.json`).

| Register | Values seen | Writer | Neighbors | Reading |
|---|---|---|---|---|
| `0xfff19508` | `0x810000`, `0x2590000` | `0x97e034` only | `0x65554322`, `0x6`, `0x25d014a`, `0x4a5036b`, … | Packed 16-bit pairs from a table upload. Not an address |
| `0xfff44324` | `0x810000` | `0x97e034` | Same sequence as `0xfff19508`'s block | The same table, uploaded to a second block |
| `0xfff4413c` | `0x540000` | `0x97e034` | `0x65554322`, `0x6`, `0x10000ac`, `0x1ac0154` | Packed pairs, same pattern |
| `0xfff4533c` | `0x5a0000` | `0x97e034` | `0x7e20007`, `0x7bd07dd`, `0x9000d` | Packed pairs |
| `0xfffb30e4` | 15 values, all single bits (`0x2` … `0x20000000`) | Kernel `0x42f1c` | Single-bit values | A bit-mask register; `0x800000` is bit 23 |
| `0xfffb3124` | 18 single-bit values | Kernel `0x42d14`, `0x42f3c`, `0x4322c` | Single-bit values | Bit mask, written 23,137 times |
| `0xfffb3154` | `0`, `0x800000`, `0x1000000` | Kernel `0x42c80`, `0x42cd4`, `0x42f68` | `0x10004011`-style values | Bit mask |

All seven are **INFERRED not to be addresses**, from the writer and the shape of the surrounding values. A literal `0x5a0000` in `0xfff4533c` coincides with the scratch base by value only. The emulator models these registers; a device that interpreted them as addresses would be an unmodeled behavior.

## DMA

See `X100T_DMA_AND_CACHE_RESEARCH.md`. In short: the emulator maps all RAM for DMA, so it cannot show which ranges a DMA engine may write. **DMA ownership of the candidate stays UNKNOWN.**

## Requirements, updated

| Requirement | Status |
|---|---|
| Outside stock's loaded units | PASS by load map |
| Not claimed by a known allocator | PASS for heap, resource manager, fonts in 13 languages |
| Not claimed by any allocator | UNKNOWN |
| MPU allows execution | Stock code sets no XN on it; hardware state UNKNOWN |
| No register-held pointer into it | The seven suspects resolved as non-addresses (INFERRED) |
| No DMA target overlaps it | UNKNOWN |
| Cache coherence for written code | UNKNOWN on hardware: stock's own sequence (DCIALL, ICIALLU, barriers) is known |
| Confirmed on hardware | Not attempted |

**NO SAFE REGION VERIFIED.**
