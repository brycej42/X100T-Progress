# X100T M50: capture-time metadata construction

*X100T research and development by Bryce Joles. Recipe-in-EXIF is a FujiMod feature; our host transformation is `recipe_exif.py` (M30).*

2026-11-30. Evidence level: static reading of firmware 1.11 and read-only emulator observation (call logs, a write watch and peeks after the run). No camera. The addresses below are observed runtime values from chart shots, not constants.

## Status: native recipe EXIF stays BLOCKED

M50 found how the header is built and in what order, but not where the destination buffer is allocated or how large it is.

## Construction order

Runs m50-exif-calls…calls4 and m50-exif-ctx record this order. Evidence: `reports/m50-prov/exif-caller.txt`, `exif-thumb.txt` and the runs' `run.json`.

| Step | Routine | Observed |
|---|---|---|
| 1 | `0x1caf794(ctx)` | context `0x179ae50`; `ctx[0]` = destination `0x5f049ac0`, the uncached alias of `0x1f049ac0`; called from `0x1cafd40` |
| 2 | `0x1cb58b8(dest, ifd0, exif, gps, …)` | writes SOI (`0x1ca1574`), the APP1 marker, length and `Exif\0\0` (`0x1ca1670`), the TIFF header (`0x1ca15b8`), IFD0 (`0x1ca170c`), the Exif IFD (`0x1ca17cc`), the remaining IFDs (`0x1ca19c8`, `0x1ca18ac`), and returns the length written |
| 3 | IFD entries | `0x1caceec` (tag builder; its context is at `0x18cdc84`) and `0x1cac9ec` / `0x1cac928` copy values from a staging record at `0x179b27c`–`0x17aa142`; the MakerNote is built by `0x1cacca4` (PrintIM, FUJIFILM) |
| 4 | back in `0x1caf794` | the length is padded to 16 bytes and stored in `ctx[2]`: **0x750 = 1,872 bytes** in this shot |
| 5 | hardware | writes the thumbnail into APP1 (model-bus page `0x1f04a000`) and the main stream after the header (`0x1f059000` onward) |

The destination comes into the JPEG module through its request: `0x1cafb70` passes `ctx + 0x54` to the seam start `0x1cb52f4`, and `ctx[0]` is written at `0x1cafcc0`. Its allocation, outside this module, was not reached within this bounded trace.

## Two limits

| Limit | Value | Evidence |
|---|---|---|
| APP1 segment format limit | 65,535 bytes; stock's APP1 is a fixed **65,468**, leaving 67 | every shot measured (M48–M50) |
| Inside APP1 | IFD0 at 8, IFD1 at 1,732, the thumbnail at 1,860 (6,800–7,562 bytes). After it come ~56 KB of mostly non-zero bytes that the tags read here do not refer to, of unknown purpose | `exif-thumb.txt` |
| Destination buffer capacity | **not identified** | — |

## What this changes

- **The stream position follows the measured header.** The header is built first, its length measured and stored, and the stream goes after it. Reserving space for metadata *before* assembly is therefore a plausible route that would not move image data.
- **APP1 itself is the binding limit.** It is fixed at 65,468 bytes, so a recipe tag inside APP1 has 67 bytes. More room means shrinking the thumbnail reserve or the unreferenced region, whose purpose is unknown. Changing either is forbidden without a format contract.
- **No speculative work was done.** Nothing was inserted, relocated or expanded.

## Next

1. Follow the request that carries `ctx[0]` back to its allocator (the recording reservation or a pool), and read its size for every IMAGE SIZE and for RAW+JPEG.
2. Establish what the ~56 KB after the thumbnail is. Is it a second preview, or reserve written by hardware?
3. Only then, consider a recipe tag of at most 67 bytes in IFD0, reserved before assembly.
