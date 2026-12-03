# X100T M49: capture-time Exif builder

*X100T research and development by Bryce Joles. Recipe-in-EXIF is a FujiMod feature. Our host transformation is `recipe_exif.py`, M30.*

2026-11-30. Evidence level: static reading of firmware 1.11 and read-only emulator observation. No camera.

## Status: in-camera recipe EXIF stays BLOCKED

M48 measured 67 bytes of APP1 headroom. M49 located where the header is built and how the file sits in memory. The buffer's allocation and capacity are still unidentified, so nothing was inserted.

## Findings

| Question | Finding | Evidence |
|---|---|---|
| Where the file is assembled | The **whole JPEG** (SOI, APP1, APP2, tables, stream) is one contiguous block in DRAM: 5,047,960 file bytes equal to DRAM from `0x1f049ac0`. The 64 bytes before it and the 32 bytes after it are zero | run m49-exif-peek, `reports/m49-prov/exif.json` |
| RAW+JPEG | The same layout at `0x1edef7c0`: the address moves with the recording mode | run m49-exif-scan-raw |
| APP1 | 65,468 bytes, II byte order, FUJIFILM MakerNote inside; **APP2 (FPXR) follows at once**, with no slack between segments | `--scan-exif` hits |
| Header writers | Still-overlay routines `0x1cae25c` (writes at `0x1cae2c4`–`0x1cae3c0`), `0x1cac9ec`, `0x1cac928` and `0x1ca2c0c`, through the copy routine `0x9c2f44` | write watch on `0x1f049000`–`0x1f05a000`, run m49-exif-watch |
| Tag set | `0x1ca36d0` uses Copyright, DateTimeOriginal, Exif pointer, Interop pointer, thumbnail offset, MakerNote, PrintIM and UserComment as immediates: the strongest candidate for the IFD builder | `reports/m49-prov/exif-static-tags.txt` |
| Stream pages | Hardware (model-bus) writes, plus a two-word copy loop in `0x1cad3ac` over the stream pages | run m49-exif-watch |
| Readers | `0x1ca7228`, `0x1cae9b8` and others parse Exif (big-endian marker lengths, string compares): playback, not capture | static |
| Allocation and capacity | **Not identified.** The buffer's address reaches the writers inside a structure; no allocator call or capacity constant was traced | — |

## Why it stays blocked

- APP1 is followed immediately by APP2, and the whole file is contiguous. A larger APP1 therefore needs the entire stream (megabytes) moved, or the file written from a different buffer.
- The zeros after the file are apparent free bytes, not established capacity.
- Using an existing field would overwrite unrelated stock data (Copyright, UserComment, the MakerNote), which the milestone forbids.
- No format was invented. Our host format (ImageDescription, `recipe_exif.py`) is unchanged, and no FujiMod compatibility is claimed.

No pixels or RAW samples were touched: every run here only reads.

## Next

1. Trace the structure that carries `0x1f049ac0` back to its allocation (the recording reservation or a fixed pool), and read its size.
2. Check that size for every IMAGE SIZE and for RAW+JPEG.
3. Only then, consider building the header with the recipe inside the 64 KiB APP1 limit, moving the stream within the proven capacity.
