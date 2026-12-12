# X100T M63: memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **No mod source changed in M63.** The 58 `mod/` and `src/` files match `records/m62-end`.

## Camera memory

| Item | Value |
|---|---|
| Mod image | 292,116 of 327,680 bytes; headroom 35,564. Image sha `812584f4…`, identical in both emulators |
| Sections | `.text` 97,896; `.bss` 194,164; `.data` 32; `.ARM.exidx` 16 |
| Mod state | 48,456 of 65,536 bytes; `.state_bss` 36,168 at `0x5f3000` |
| Regions | film adapter `0x4d0000`; menu data `0x510000`; image `0x5a0000`; state `0x5f0000`–`0x600000` (`memory_layout.REGIONS`, unchanged) |
| Still-pass scratch | 503,168 bytes peak |
| Spill | off |
| New full-resolution buffer | none |

## Loader-side (experimental, host only)

| Item | Value |
|---|---|
| Install plan | `plan.bin` 4,773,220 bytes. Mostly the recorded 3.4 MB tile-site arena read and the image |
| Guest writes per load | boot 166,792 bytes (418 writes) + install 333,600 bytes (93 writes) |
| L1 | zeroes the mod regions `0x4d0000`–`0x600000` (1,245,184 bytes): the same regions the approved emulator holds at zero. No new region |

Host process memory was not measured.

**Camera memory and emulator host memory are separate:** none of the loader-side figures are camera memory.

No memory region was scanned, claimed or verified for hardware.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
