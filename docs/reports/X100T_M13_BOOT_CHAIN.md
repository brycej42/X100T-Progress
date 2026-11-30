# X100T milestone 13: boot chain

*FujiMod and the EXR II boot research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static analysis of the verified X100T 1.11 update (SHA-256 `8c84b29e…f3dd3d`), the X70 1.10 update (`7dd5b358…`), the X70-captured EXR II boot ROM (`4ecedfbf…`, from an FF80 CPU-visible read, not a chip dump) and emulated **unmodified stock**. Scripts `reports/m13_boot_static.py`, `src/x100t_dev/boot_audit.py`. **Nothing was built for or run on a camera. NO SAFE REGION VERIFIED.**

This supersedes nothing in `X100T_BOOT_RESEARCH.md`; it adds the stage table, the ROM boundary and one new X100T-vs-X70 header finding.

## The X100T boot ROM is not in evidence

No X100T boot ROM has been captured or obtained. Everything before the loader's first instruction is **UNKNOWN for X100T**. The X70's ROM was read over FF80 as CPU-visible bytes (`research/hardware/ff80-bootrom-20261003T190308Z-d56f5032`), and the X100V's Topaz window separately; neither is an X100T ROM, and neither is a physical-chip dump. The stage table marks every ROM-stage row UNKNOWN for X100T and states only what the X70 ROM shows.

## Stage table

Addresses are **runtime RAM addresses** unless marked. "In emulator" = the stage runs in a stock emulated boot with borrowed device models. "On X100T hardware" is **never** for any stage: no stage of this firmware has been measured on an X100T.

| # | Stage | Responsible code | Evidence source | Entry condition | Expected memory state | Input media | Output state | Addresses | In emulator | X70 difference | Unknowns |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Power-on, reset vector | SoC boot ROM | X70 ROM only | Power applied | ROM mapped low; SRAM only | — | ROM executing | X70 reset `0x80000000` region | No (ROM not modeled for X100T) | X70 ROM captured; X100T **UNKNOWN** | Entry CPU state, ROM size, which core runs |
| 1 | ROM boot-source select | X70 ROM `0x80000260` | X70 ROM only | Reset | SRAM | Boot-source strap + GPIO | Picks NAND / SD / external | X70 `0xfff98000` bits 0–2 | No | X70 selector traced; X100T **UNKNOWN** | X100T straps, whether the external branch exists |
| 2 | ROM clock/DRAM init | X70 ROM `0x80000304` | X70 ROM; X100T header data | Source chosen | DRAM comes up | 1 KiB header | DRAM usable | header `+0x60…` → `0xfff99000`, `0xfff88000` | No | **X100T header differs in one word** (below) | Whether the X100T ROM is byte-identical |
| 3 | ROM loads loader to RAM 0 | X70 ROM FAT/NAND path | X70 ROM; X100T load map | DRAM up | Loader at `0x0` | NAND or `ffboot.bin` | Loader resident, handoff to `0x0` | X70 handoff `0x80002298`→RAM 0 | No | Load map resolves for X100T (`sd-boot.json`) | X100T ROM load path unmeasured |
| 4 | Loader entry, CP15/MPU setup | X100T loader | **X100T stock** | ROM handoff | Vectors + CP15 + MPU set | Loader image | MPU regions 0–4, caches configured | entry `0x0`, branch `0x1800`→`0x18c4`, CP15 `0x1a58`–`0x1a90` | Yes | Loader differs 5,351/262,144 bytes | ROM-provided entry state |
| 5 | Loader loads kernels | X100T loader | **X100T stock** | Loader running | Kernels placed | NAND/section table | Kernels at `0x40000`, `0xd0000` | reader `0x2344`, kernel reads `0x1d74/0x1d80` | Yes | Addresses shared, sizes near-equal | ECC/bad-block handling on hardware |
| 6 | Loader decompresses sections | X100T loader `0x1dec`/`0x2278` | **X100T stock** | Kernels in RAM | Units 2–5 decoded | NAND | Resident units resident | section-4 stream `0x1d84` | Yes | Unit sizes differ | method4 decompressor details |
| 7 | Application entry | Unit 4/5 | **X100T stock** | Sections resident | App stack/heap | — | RTOS + app start | app entries `0x9413dc`, `0x10c1f08` | Yes | Entries differ from X70 | — |
| 8 | MPU overlay guards | `0x8a0700`/`0x8a0724` | **X100T stock** | App running | Guard windows over arena | — | Regions 5–7 gate overlay loads | caller `0x9dc8ec`, args `0xdcd8d0` | Yes (one prefetch abort at boot) | Same two routines | Hardware abort behavior |
| 9 | Overlay demand loading | Overlay arena | emulator | Access to unloaded range | Overlay bank swapped in | NAND | Overlay resident | arena `0x1980000`–`0x1f40000` | Yes | Arena base differs (`0x19a0000`) | Unload/evict policy |
| 10 | Task scheduler, UI, settings | App | emulator | App running | Full RTOS | NAND settings | REC, UI 3 / system 1 | `ui_mode` `0xcb7e74` | Yes | — | — |

## Loader boot path (VERIFIED IN ORIGINAL X100T FIRMWARE)

From `reports/m13_boot_static.py` and `reports/m13-boot/static.json`:

- Loader SHA-256 `90ecb72c…`, 262,144 bytes, raw in the DAT at offset `0x4025c` after `0xff` inversion.
- Vector table at `0x20`: reset `0x1800`, undef `0x4c`, svc `0x64`, prefetch `0x50`, data `0x58`, reserved `0x60`, IRQ `0xc0`, FIQ `0x90`. The non-reset handlers are small fault handlers ending in `B .` self-loops.
- Error self-branch loops at `0x1f40`, `0x1f80`, `0x1fb8`, `0x2000` (and the kernel copies at `0x1004c`+), byte-identical to the X70. These are the loader's terminal failure traps: a bad section table, kernel read or decompression stops here before any application diagnostic (matches `research/firmware-failure-model.md` F08).
- `0x1e74` is the load/relocate routine: it writes a config tag `0x22b` to `0x40020000`/`0x40020004`, copies a block via the uncached alias, and pokes four MMIO control words before calling the section loader at `0x205c`.

## New finding: the ROM boot header differs in one word (VERIFIED IN ORIGINAL X100T FIRMWARE)

The 1 KiB ROM boot header (native `0..0x200` + `0x800..0xa00`) is the structure the EXR II ROM's clock/DRAM initializer consumes (`research/exr2-usb-boot.md`). Comparing X100T and X70:

- X100T header SHA-256 `f62d62b2…`; X70 `79859bdd…`.
- They differ in **exactly one 32-bit word**: offset `+0x200` is `0x04010001` on the X70 and **`0x04040001` on the X100T**.
- In the X70 ROM initializer (`0x80000304`), `str r1,[r0,#0x208]` at `0x80000350` writes header word `[+0x14]` to DRAM-controller base `0xfff99000+0x208`; the `+0x60…+0x350` fields are poked into the clock (`0xfff88000`), boot-source (`0xfff98000`), DRAM (`0xfff99000`) and GPIO (`0xfffb3000`) blocks one by one. Header `+0x200` sits in the DRAM-parameter array that this routine streams into `0xfff99000`.
- The leading words are the same magic on both: `0x00ffaa55`, `0x01234567`, `0x89abcdef`, `0`, `0x300`, `0x11`, `0x2`, `0`.

INFERRED: the single changed word is a DRAM-timing/geometry parameter, consistent with a different memory part or density between the two bodies. It is **not** proof of a different ROM: the header lives in the application DAT, not the ROM. It does establish that X100T DRAM bring-up is not bit-identical to the X70, so an X70 DRAM assumption cannot be reused unchecked.

## What stays UNKNOWN for X100T

- The boot ROM bytes, size, entry CPU state, and boot-source strap.
- Whether the X100T ROM has the external-to-RAM loader branch Jake found only in the EXR II (X70-captured) ROM.
- BSS clearing location (load-map `bss` fields are 0; it happens in code not yet located).
- Secondary-core release (left to the stock loader; hardware unmodeled).
- MPU/cache state handed over by the ROM.

## Next

1. Trace BSS clearing and the runtime allocator under emulation (carried from `X100T_BOOT_RESEARCH.md`).
2. Trace overlay load/unload.
3. Any X100T ROM evidence must come from a read-only hardware capture (`X100T_M13_BOOT_ROM_EVIDENCE.md`).
