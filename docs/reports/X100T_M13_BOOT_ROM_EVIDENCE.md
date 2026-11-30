# X100T milestone 13: boot ROM evidence gap

*FujiMod and the EXR II ROM research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Read-only inventory of ROM evidence. **No X100T boot ROM exists in this workspace.** No camera was operated.

## What ROM captures exist (and for which body)

| Asset | Body | Base / size | SHA-256 | Method | What it is |
|---|---|---|---|---|---|
| `research/hardware/ff80-bootrom-20261003…/bootrom.bin` | **X70 1.39** | `0x80000000` / 16 KiB | `4ecedfbf…` | FF80 service read, `op 0x200001/sub2`, ≤256-byte requests | EXR II CPU-visible ROM bytes; version `JASM_A_1`. Matches published X-E2 FF4227 SHA-1 |
| `firmware/exr-processor/boot-rom/rom-80000000.bin.zst` | EXR / EXR Pro (not II) | `0x80000000` / 16 KiB (8 KiB ×2) | `7dc7e332…` | Owner-supplied | Older generation; version `LUPI_A_1` |
| `research/hardware/ff80-bootrom-20261021…/bootrom.bin` | **X100V 1.66** | `0xfff00000` / 32 KiB | `2a8b6998…` | Two FF80 CPU reads concatenated | X-Processor-4 Topaz window, wrong family for X100T |
| `firmware/x100vi/boot-rom/rom-fff00000.bin.zst` | X100VI | `0xfff00000` | — | — | X-Processor-5, wrong family |
| `firmware/x-processor-pro/boot-rom/rom-fff00000.bin.zst` | X-Processor Pro | `0xfff00000` | — | — | Wrong family |

**None is an X100T capture.** The X100T is EXR Processor II, so the closest asset is the X70 EXR II ROM. Using it for the X100T is a processor-family inference, never an X100T measurement.

## Where each required ROM fact can come from

| Fact | Recoverable from X100T stock firmware? | From public arch docs? | From X70 ROM analysis? | Needs an X100T ROM dump? | Needs physical measurement? |
|---|---|---|---|---|---|
| Reset vector / entry CPU state | No (loader entry only) | No | Inferred only | **Yes** | Yes |
| Boot-source select bits | No | Partly (`0xfff98000` low 3 bits, public EXR II CPU wiki) | Selector traced on X70 | For X100T values: **Yes** | Yes (strap levels) |
| Clock/DRAM header consumption | The header is in the DAT (one X100T word differs, `X100T_M13_BOOT_CHAIN.md`) | No | Initializer traced on X70 | To confirm the ROM applies it identically: **Yes** | Yes |
| ROM load path (NAND/SD/FAT) | Load map resolves (`sd-boot.json`) | No | X70 FAT path `0x8000082c`, handoff `0x80002298` | **Yes** | Yes |
| External-to-RAM loader branch | No | No (Fujihack writeup is a lead, no addresses) | Present only in the EXR II (X70) ROM, transport unidentified | **Yes** | Yes |
| ROM size / full extent | No | No | X70 CPU-visible window is 16 KiB, "not a physical-chip extent" | **Yes** | Yes (chip read) |
| MPU/cache state at handoff | No | No | Not in the ROM window | **Yes** | Yes |

## ROM behaviors that block safe physical execution (evidence inventory)

Each row is a behavior that, if different on the X100T from what the X70 ROM shows, could cause an unrecoverable failure. All are **UNKNOWN for X100T**.

1. Whether the X100T ROM offers any external (SD/USB) ingress at all, or only NAND.
2. The boot-source strap the X100T samples, and whether it is reachable by buttons.
3. Whether the ROM re-applies or trusts the loader's MPU/cache setup.
4. Whether a failed load re-enters the ROM (a retry/recovery entry) or dead-loops.
5. The DRAM parameters the ROM expects (one header word already differs).
6. Secondary-core release timing.

## Rules kept

- No ROM image is claimed for the X100T; the stage table in `X100T_M13_BOOT_CHAIN.md` marks every ROM stage UNKNOWN.
- No ROM bytes or instructions were invented, and the emulator was not patched to supply a ROM.
- The only way to close this gap is a read-only X100T ROM capture (for example an FF80 CPU-visible read on an owner's camera, as was done for the X70), which is a separately authorized hardware phase, not part of this milestone.
